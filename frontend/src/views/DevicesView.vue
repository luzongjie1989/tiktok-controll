<template>
  <div>
    <el-card style="margin-bottom: 16px">
      <div style="display: flex; gap: 12px; flex-wrap: wrap; align-items: center">
        <el-button type="primary" @click="syncStf">同步 DeviceFarmer STF 设备</el-button>
        <el-button type="primary" plain @click="scanAdb">扫描本机 ADB 设备</el-button>
        <el-button type="success" plain @click="wifiDialogVisible = true">WiFi ADB 无线连接</el-button>
        <el-button @click="dialogVisible = true">手动录入设备</el-button>
        <el-divider direction="vertical" />
        <el-button type="success" :disabled="!selectedSerials.length" @click="runBatch('open_app')">
          批量打开 TikTok ({{ selectedSerials.length }})
        </el-button>
        <el-button type="warning" :disabled="!selectedSerials.length" @click="runBatch('home')">
          批量返回桌面
        </el-button>
        <el-button :disabled="!selectedSerials.length" @click="runBatch('screenshot')">
          批量截屏
        </el-button>
      </div>
    </el-card>

    <el-card>
      <el-table :data="devices" v-loading="loading" @selection-change="onSelectionChange">
        <el-table-column type="selection" width="48" />
        <el-table-column prop="name" label="设备名" width="120" />
        <el-table-column prop="serial" label="ADB 序列号" min-width="150" />
        <el-table-column prop="model" label="型号 / 系统" width="140">
          <template #default="{ row }">{{ row.model }} {{ row.android_version }}</template>
        </el-table-column>
        <el-table-column prop="market_group" label="市场分组" width="90" />
        <el-table-column prop="battery_level" label="电量" width="75">
          <template #default="{ row }">{{ row.battery_level }}%</template>
        </el-table-column>
        <el-table-column prop="lan_ip" label="固定内网IP" width="125" />
        <el-table-column prop="exit_ip" label="独立出口IP" width="125" />
        <el-table-column prop="status" label="状态" width="85">
          <template #default="{ row }">
            <el-tag :type="row.status === 'online' ? 'success' : row.status === 'busy' ? 'warning' : 'info'">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作 (STF / uiautomator2)" width="290">
          <template #default="{ row }">
            <el-button link type="primary" @click="openStf(row.stf_url)">STF控屏</el-button>
            <el-button link type="success" @click="previewU2Screen(row.serial)">u2截屏</el-button>
            <el-button link type="warning" @click="claimStf(row.serial)">STF桥接</el-button>
            <el-button link @click="launchScrcpy(row.serial)">scrcpy</el-button>
            <el-button link type="danger" @click="removeDevice(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="录入实体手机设备" width="460px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="ADB 序列号"><el-input v-model="form.serial" placeholder="例如 R5CR123456" /></el-form-item>
        <el-form-item label="设备备注名"><el-input v-model="form.name" placeholder="例如 美区手机001" /></el-form-item>
        <el-form-item label="市场分组"><el-input v-model="form.market_group" placeholder="US / SEA / EU" /></el-form-item>
        <el-form-item label="固定内网IP"><el-input v-model="form.lan_ip" placeholder="192.168.10.101" /></el-form-item>
        <el-form-item label="独立出口IP"><el-input v-model="form.exit_ip" placeholder="美国住宅/ISP出口IP" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreate">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="wifiDialogVisible" title="WiFi ADB 无线连接" width="460px">
      <el-form :model="wifiForm" label-width="110px">
        <el-form-item label="无线调试地址">
          <el-input v-model="wifiForm.address" placeholder="例如 192.168.3.38:37173" />
        </el-form-item>
        <el-form-item label="配对地址(可选)">
          <el-input v-model="wifiForm.pair_address" placeholder="未配对时填，如 192.168.3.38:40090" />
        </el-form-item>
        <el-form-item label="配对码(可选)">
          <el-input v-model="wifiForm.pair_code" placeholder="6位配对码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="wifiDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="wifiConnecting" @click="submitWifiConnect">连接并同步</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="previewVisible" :title="`uiautomator2 实时画面 - ${previewSerial}`" width="420px">
      <div v-loading="previewLoading" style="text-align: center; min-height: 240px">
        <img v-if="previewImage" :src="previewImage" style="max-width: 100%; border-radius: 8px" />
        <el-empty v-else description="暂无画面（请确认设备已通过 ADB 或 STF 连接）" />
      </div>
      <template #footer>
        <el-button @click="previewU2Screen(previewSerial)">刷新画面</el-button>
        <el-button type="primary" @click="previewVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import { api } from "../api/endpoints";

const loading = ref(false);
const devices = ref<any[]>([]);
const selectedSerials = ref<string[]>([]);
const dialogVisible = ref(false);
const form = reactive({ serial: "", name: "", market_group: "US", lan_ip: "", exit_ip: "" });

const wifiDialogVisible = ref(false);
const wifiConnecting = ref(false);
const wifiForm = reactive({ address: "192.168.3.38:37173", pair_address: "", pair_code: "" });

const previewVisible = ref(false);
const previewLoading = ref(false);
const previewSerial = ref("");
const previewImage = ref("");

async function loadDevices() {
  loading.value = true;
  try {
    const { data } = await api.listDevices();
    devices.value = data;
  } finally {
    loading.value = false;
  }
}

function onSelectionChange(rows: any[]) {
  selectedSerials.value = rows.map((r) => r.serial);
}

async function syncStf() {
  const { data } = await api.syncStfDevices();
  if (data.connected) {
    ElMessage.success(`已从 DeviceFarmer STF 同步 ${data.synced} 台设备`);
    await loadDevices();
  } else {
    ElMessage.warning(data.message || "STF 未连接");
  }
}

async function scanAdb() {
  const { data } = await api.scanAdbDevices();
  const detail = data.discovered === 0 && data.raw_stderr ? ` (${data.raw_stderr})` : "";
  ElMessage[data.discovered > 0 ? "success" : "info"](
    `ADB可用: ${data.adb_available}，发现设备: ${data.discovered}${detail}`
  );
  await loadDevices();
}

async function submitWifiConnect() {
  if (!wifiForm.address) return ElMessage.warning("请填写无线调试地址 IP:端口");
  wifiConnecting.value = true;
  try {
    const { data } = await api.adbConnectWifi(wifiForm);
    ElMessage[data.ok ? "success" : "warning"](data.connect_output || "连接完成");
    if (data.ok) wifiDialogVisible.value = false;
    await loadDevices();
  } finally {
    wifiConnecting.value = false;
  }
}

async function claimStf(serial: string) {
  const { data } = await api.claimStfDevice(serial);
  if (data.ok) {
    ElMessage.success(`STF 远程 ADB 已开启：${data.remote_connect_url}`);
  } else {
    ElMessage.warning(data.message || "STF 桥接失败");
  }
}

async function previewU2Screen(serial: string) {
  previewSerial.value = serial;
  previewVisible.value = true;
  previewLoading.value = true;
  previewImage.value = "";
  try {
    const { data } = await api.getU2Screenshot(serial);
    if (data.ok) {
      previewImage.value = data.image_base64;
    } else {
      ElMessage.warning(data.message || "截屏失败");
    }
  } finally {
    previewLoading.value = false;
  }
}

async function submitCreate() {
  if (!form.serial) return ElMessage.warning("请填写 ADB 序列号");
  await api.createDevice(form);
  dialogVisible.value = false;
  Object.assign(form, { serial: "", name: "", market_group: "US", lan_ip: "", exit_ip: "" });
  await loadDevices();
}

async function runBatch(action: string) {
  const { data } = await api.batchAction({ serials: selectedSerials.value, action });
  const okCount = data.results.filter((r: any) => r.ok).length;
  ElMessage.info(`引擎[${data.engine}] 已向 ${selectedSerials.value.length} 台设备下发 ${action}，成功 ${okCount} 台`);
}

function openStf(url: string) {
  window.open(url, "_blank");
}

async function launchScrcpy(serial: string) {
  const { data } = await api.startScrcpy(serial);
  ElMessage[data.ok ? "success" : "warning"](data.message);
}

async function removeDevice(id: number) {
  await api.deleteDevice(id);
  await loadDevices();
}

onMounted(loadDevices);
</script>
