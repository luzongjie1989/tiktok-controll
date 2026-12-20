<template>
  <el-tabs v-model="activeTab">
    <el-tab-pane label="精选联盟选品库" name="products">
      <el-card style="margin-bottom: 16px">
        <el-button type="primary" @click="productDialog = true">新增选品</el-button>
      </el-card>
      <el-card>
        <el-table :data="products">
          <el-table-column prop="title" label="商品名称" min-width="180" />
          <el-table-column prop="category" label="类目" width="100" />
          <el-table-column prop="price_usd" label="售价($)" width="100" />
          <el-table-column prop="commission_rate" label="佣金(%)" width="100" />
          <el-table-column prop="sales_count" label="销量" width="100" />
        </el-table>
      </el-card>
    </el-tab-pane>

    <el-tab-pane label="视频素材库" name="materials">
      <el-card style="margin-bottom: 16px">
        <el-button type="primary" @click="materialDialog = true">登记视频素材</el-button>
      </el-card>
      <el-card>
        <el-table :data="materials">
          <el-table-column prop="title" label="素材标题" min-width="180" />
          <el-table-column prop="category" label="类目" width="100" />
          <el-table-column prop="stage" label="阶段" width="110">
            <template #default="{ row }">
              <el-tag>{{ row.stage }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="file_path" label="路径" min-width="200" />
        </el-table>
      </el-card>
    </el-tab-pane>
  </el-tabs>

  <el-dialog v-model="productDialog" title="新增选品" width="440px">
    <el-form :model="productForm" label-width="90px">
      <el-form-item label="商品名称"><el-input v-model="productForm.title" /></el-form-item>
      <el-form-item label="类目"><el-input v-model="productForm.category" /></el-form-item>
      <el-form-item label="售价(USD)"><el-input-number v-model="productForm.price_usd" :min="0" :precision="2" /></el-form-item>
      <el-form-item label="佣金(%)"><el-input-number v-model="productForm.commission_rate" :min="0" :max="100" /></el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="productDialog = false">取消</el-button>
      <el-button type="primary" @click="submitProduct">保存</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="materialDialog" title="登记视频素材" width="440px">
    <el-form :model="materialForm" label-width="90px">
      <el-form-item label="素材标题"><el-input v-model="materialForm.title" /></el-form-item>
      <el-form-item label="类目"><el-input v-model="materialForm.category" /></el-form-item>
      <el-form-item label="阶段">
        <el-select v-model="materialForm.stage" style="width: 100%">
          <el-option label="原始素材 (raw)" value="raw" />
          <el-option label="剪辑版本 (edited)" value="edited" />
          <el-option label="已发布 (published)" value="published" />
        </el-select>
      </el-form-item>
      <el-form-item label="文件路径"><el-input v-model="materialForm.file_path" placeholder="/materials/beauty/001.mp4" /></el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="materialDialog = false">取消</el-button>
      <el-button type="primary" @click="submitMaterial">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { api } from "../api/endpoints";

const activeTab = ref("products");
const products = ref<any[]>([]);
const materials = ref<any[]>([]);
const productDialog = ref(false);
const materialDialog = ref(false);
const productForm = reactive({ title: "", category: "美妆", price_usd: 19.9, commission_rate: 15 });
const materialForm = reactive({ title: "", category: "美妆", stage: "raw", file_path: "" });

async function loadAll() {
  const [pRes, mRes] = await Promise.all([api.listProducts(), api.listMaterials()]);
  products.value = pRes.data;
  materials.value = mRes.data;
}

async function submitProduct() {
  if (!productForm.title) return;
  await api.createProduct(productForm);
  productDialog.value = false;
  productForm.title = "";
  await loadAll();
}

async function submitMaterial() {
  if (!materialForm.title) return;
  await api.createMaterial(materialForm);
  materialDialog.value = false;
  materialForm.title = "";
  await loadAll();
}

onMounted(loadAll);
</script>
