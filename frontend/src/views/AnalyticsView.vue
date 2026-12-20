<template>
  <div>
    <el-card style="margin-bottom: 16px">
      <el-button type="primary" @click="dialogVisible = true">录入运营日报数据</el-button>
    </el-card>

    <el-card>
      <el-table :data="stats">
        <el-table-column prop="stat_date" label="日期" width="120" />
        <el-table-column prop="account_id" label="账号ID" width="90" />
        <el-table-column prop="videos_published" label="发布视频" width="100" />
        <el-table-column prop="views" label="播放量" width="110" />
        <el-table-column prop="product_clicks" label="商品点击" width="100" />
        <el-table-column prop="orders" label="成交订单" width="100" />
        <el-table-column prop="estimated_commission_usd" label="预估佣金($)" width="120" />
        <el-table-column prop="settled_commission_usd" label="已结算佣金($)" width="130" />
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="录入运营日报" width="440px">
      <el-form :model="form" label-width="110px">
        <el-form-item label="账号ID"><el-input-number v-model="form.account_id" :min="1" /></el-form-item>
        <el-form-item label="日期"><el-input v-model="form.stat_date" placeholder="2026-12-20" /></el-form-item>
        <el-form-item label="播放量"><el-input-number v-model="form.views" :min="0" /></el-form-item>
        <el-form-item label="成交订单"><el-input-number v-model="form.orders" :min="0" /></el-form-item>
        <el-form-item label="预估佣金($)"><el-input-number v-model="form.estimated_commission_usd" :min="0" :precision="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitStat">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { api } from "../api/endpoints";

const stats = ref<any[]>([]);
const dialogVisible = ref(false);
const form = reactive({
  account_id: 1,
  stat_date: new Date().toISOString().slice(0, 10),
  videos_published: 1,
  views: 0,
  orders: 0,
  estimated_commission_usd: 0,
});

async function loadStats() {
  const { data } = await api.listStats();
  stats.value = data;
}

async function submitStat() {
  await api.createStat(form);
  dialogVisible.value = false;
  await loadStats();
}

onMounted(loadStats);
</script>
