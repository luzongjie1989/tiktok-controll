<template>
  <div v-loading="loading">
    <el-row :gutter="16" style="margin-bottom: 16px">
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="实体设备总数 / 在线" :value="metrics.total_devices">
            <template #suffix> / {{ metrics.online_devices }} 在线</template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="矩阵账号数" :value="metrics.total_accounts" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="累计调度任务" :value="metrics.total_tasks" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="预估佣金 (USD)" :value="metrics.estimated_commission_usd" :precision="2" prefix="$" />
        </el-card>
      </el-col>
    </el-row>

    <el-card header="核心技术栈组件状态">
      <el-descriptions :column="3" border>
        <el-descriptions-item label="Redis 任务调度">
          <el-tag :type="infra.redis_connected ? 'success' : 'warning'">
            {{ infra.redis_connected ? "已连接 Redis" : "内存降级模式" }} (待处理: {{ infra.queue_pending }})
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="DeviceFarmer STF">
          <el-tag :type="infra.stf_configured ? 'success' : 'info'">
            {{ infra.stf_configured ? "已配置 Token" : "未配置 Token" }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="ADB 驱动">
          <el-tag :type="infra.adb_available ? 'success' : 'danger'">
            {{ infra.adb_available ? "可用" : "未检测到 adb" }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="scrcpy 投屏">
          <el-tag :type="infra.scrcpy_available ? 'success' : 'info'">
            {{ infra.scrcpy_available ? "可用" : "未检测到 scrcpy" }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="uiautomator2 自动化">
          <el-tag :type="infra.uiautomator2_available ? 'success' : 'info'">
            {{ infra.uiautomator2_available ? "已安装" : "未安装（可选）" }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="选品 / 素材库">
          {{ metrics.total_products }} 个商品 / {{ metrics.total_materials }} 条素材
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { api } from "../api/endpoints";

const loading = ref(false);
const metrics = reactive({
  total_devices: 0,
  online_devices: 0,
  total_accounts: 0,
  total_tasks: 0,
  total_products: 0,
  total_materials: 0,
  total_orders: 0,
  estimated_commission_usd: 0,
});
const infra = reactive({
  redis_connected: false,
  queue_pending: 0,
  stf_configured: false,
  adb_available: false,
  scrcpy_available: false,
  uiautomator2_available: false,
});

async function loadData() {
  loading.value = true;
  try {
    const { data } = await api.getOverview();
    Object.assign(metrics, data.metrics);
    Object.assign(infra, data.infrastructure);
  } finally {
    loading.value = false;
  }
}

onMounted(loadData);
</script>
