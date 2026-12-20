<template>
  <div>
    <el-card style="margin-bottom: 16px">
      <el-button type="primary" @click="dialogVisible = true">新增矩阵账号</el-button>
    </el-card>

    <el-card>
      <el-table :data="accounts" v-loading="loading">
        <el-table-column prop="username" label="账号名称" min-width="150" />
        <el-table-column prop="platform" label="平台" width="100" />
        <el-table-column prop="country" label="市场" width="90" />
        <el-table-column prop="category" label="带货类目" width="110" />
        <el-table-column prop="device_id" label="绑定设备ID" width="110" />
        <el-table-column prop="followers" label="粉丝数" width="100" />
        <el-table-column prop="operator" label="负责人" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'warning'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90">
          <template #default="{ row }">
            <el-button link type="danger" @click="removeAccount(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="新增矩阵账号" width="460px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="账号名称"><el-input v-model="form.username" placeholder="@us_beauty_01" /></el-form-item>
        <el-form-item label="平台"><el-input v-model="form.platform" /></el-form-item>
        <el-form-item label="所属市场"><el-input v-model="form.country" /></el-form-item>
        <el-form-item label="带货类目"><el-input v-model="form.category" placeholder="美妆 / 家居 / 3C / 宠物" /></el-form-item>
        <el-form-item label="粉丝数"><el-input-number v-model="form.followers" :min="0" /></el-form-item>
        <el-form-item label="负责人"><el-input v-model="form.operator" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import { api } from "../api/endpoints";

const loading = ref(false);
const accounts = ref<any[]>([]);
const dialogVisible = ref(false);
const form = reactive({
  username: "",
  platform: "TikTok",
  country: "US",
  category: "美妆",
  followers: 1000,
  operator: "",
});

async function loadAccounts() {
  loading.value = true;
  try {
    const { data } = await api.listAccounts();
    accounts.value = data;
  } finally {
    loading.value = false;
  }
}

async function submitCreate() {
  if (!form.username) return ElMessage.warning("请填写账号名称");
  await api.createAccount(form);
  dialogVisible.value = false;
  form.username = "";
  await loadAccounts();
}

async function removeAccount(id: number) {
  await api.deleteAccount(id);
  await loadAccounts();
}

onMounted(loadAccounts);
</script>
