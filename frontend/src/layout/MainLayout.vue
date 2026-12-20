<template>
  <el-container class="layout-root">
    <el-aside width="220px" class="sidebar">
      <div class="brand">TikTok 群控平台</div>
      <el-menu
        :default-active="route.path"
        router
        background-color="#141923"
        text-color="#c0c8d6"
        active-text-color="#409eff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataBoard /></el-icon>
          <span>架构总览</span>
        </el-menu-item>
        <el-menu-item index="/devices">
          <el-icon><Iphone /></el-icon>
          <span>设备集群 (STF/ADB)</span>
        </el-menu-item>
        <el-menu-item index="/accounts">
          <el-icon><User /></el-icon>
          <span>账号管理</span>
        </el-menu-item>
        <el-menu-item index="/tasks">
          <el-icon><List /></el-icon>
          <span>Redis 任务调度</span>
        </el-menu-item>
        <el-menu-item index="/affiliate">
          <el-icon><Goods /></el-icon>
          <span>精选联盟选品/素材</span>
        </el-menu-item>
        <el-menu-item index="/analytics">
          <el-icon><TrendCharts /></el-icon>
          <span>数据统计</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        <span class="page-title">{{ route.meta.title || "控制台" }}</span>
        <div class="header-right">
          <el-tag type="success" effect="light">FastAPI + Redis + STF/ADB</el-tag>
        </div>
      </el-header>
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { useRoute } from "vue-router";

const route = useRoute();
</script>

<style scoped>
.layout-root {
  height: 100vh;
}
.sidebar {
  background-color: #141923;
  color: #fff;
}
.brand {
  height: 60px;
  line-height: 60px;
  text-align: center;
  font-size: 16px;
  font-weight: 700;
  border-bottom: 1px solid #242c3c;
  letter-spacing: 0.5px;
}
.header {
  background: #fff;
  border-bottom: 1px solid #ebeef5;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.page-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}
.main-content {
  padding: 20px;
  overflow-y: auto;
}
</style>
