<template>
  <div>
    <el-card style="margin-bottom: 16px">
      <div style="display: flex; justify-content: space-between; align-items: center">
        <div>
          <el-button type="primary" @click="dialogVisible = true">创建调度任务</el-button>
          <el-button @click="loadData">刷新队列</el-button>
        </div>
        <el-tag :type="queueStatus.redis_connected ? 'success' : 'warning'">
          队列引擎：{{ queueStatus.backend }} | 待消费：{{ queueStatus.pending_jobs }}
        </el-tag>
      </div>
    </el-card>

    <el-card>
      <el-table :data="tasks" v-loading="loading">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="任务名称" min-width="160" />
        <el-table-column prop="task_type" label="任务类型" width="170" />
        <el-table-column prop="mode" label="模式" width="110" />
        <el-table-column prop="target_serials" label="目标设备" min-width="180" />
        <el-table-column prop="status" label="状态" width="110">
          <template #default="{ row }">
            <el-tag :type="statusTag(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="result_log" label="执行日志" min-width="220" show-overflow-tooltip />
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="下发 Redis 调度任务 (STF + uiautomator2)" width="520px">
      <el-form :model="form" label-width="110px">
        <el-form-item label="任务名称"><el-input v-model="form.name" placeholder="例如：定时检查店铺未读消息" /></el-form-item>
        <el-form-item label="任务类型">
          <el-select v-model="form.task_type" style="width: 100%">
            <el-option label="u2 设备健康体检 (rpa_device_health_check)" value="rpa_device_health_check" />
            <el-option label="u2 检查店铺消息 (rpa_check_messages)" value="rpa_check_messages" />
            <el-option label="打开 TikTok (open_app)" value="open_app" />
            <el-option label="批量截屏 (screenshot)" value="screenshot" />
            <el-option label="同步点击 (sync_tap)" value="sync_tap" />
          </el-select>
        </el-form-item>
        <el-form-item label="执行模式">
          <el-radio-group v-model="form.mode">
            <el-radio value="independent">独立任务</el-radio>
            <el-radio value="sync">同步群控</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="经由 STF 桥接">
          <el-switch v-model="form.use_stf" active-text="先申请 STF 占用并 remoteConnect" />
        </el-form-item>
        <el-form-item label="设备序列号">
          <el-input v-model="form.serialsText" placeholder="多个序列号用英文逗号分隔" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreate">入队执行</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import { api } from "../api/endpoints";

const loading = ref(false);
const tasks = ref<any[]>([]);
const queueStatus = reactive({ redis_connected: false, backend: "memory", pending_jobs: 0 });
const dialogVisible = ref(false);
const form = reactive({
  name: "",
  task_type: "rpa_device_health_check",
  mode: "independent",
  use_stf: false,
  serialsText: "",
});

function statusTag(status: string) {
  if (status === "completed") return "success";
  if (status === "failed") return "danger";
  if (status === "running") return "warning";
  return "info";
}

async function loadData() {
  loading.value = true;
  try {
    const [tRes, qRes] = await Promise.all([api.listTasks(), api.getQueueStatus()]);
    tasks.value = tRes.data;
    Object.assign(queueStatus, qRes.data);
  } finally {
    loading.value = false;
  }
}

async function submitCreate() {
  if (!form.name) return ElMessage.warning("请填写任务名称");
  const target_serials = form.serialsText
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  await api.createTask({
    name: form.name,
    task_type: form.task_type,
    mode: form.mode,
    target_serials,
    payload: { use_stf: form.use_stf },
  });
  dialogVisible.value = false;
  form.name = "";
  form.serialsText = "";
  ElMessage.success("任务已写入调度队列");
  await loadData();
}

onMounted(loadData);
</script>
