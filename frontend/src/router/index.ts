import { createRouter, createWebHistory } from "vue-router";
import MainLayout from "../layout/MainLayout.vue";
import DashboardView from "../views/DashboardView.vue";
import DevicesView from "../views/DevicesView.vue";
import AccountsView from "../views/AccountsView.vue";
import TasksView from "../views/TasksView.vue";
import AffiliateView from "../views/AffiliateView.vue";
import AnalyticsView from "../views/AnalyticsView.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      component: MainLayout,
      redirect: "/dashboard",
      children: [
        { path: "dashboard", name: "Dashboard", component: DashboardView, meta: { title: "架构总览" } },
        { path: "devices", name: "Devices", component: DevicesView, meta: { title: "设备集群与群控" } },
        { path: "accounts", name: "Accounts", component: AccountsView, meta: { title: "账号管理" } },
        { path: "tasks", name: "Tasks", component: TasksView, meta: { title: "Redis 任务调度" } },
        { path: "affiliate", name: "Affiliate", component: AffiliateView, meta: { title: "精选联盟（选品/素材）" } },
        { path: "analytics", name: "Analytics", component: AnalyticsView, meta: { title: "数据统计" } },
      ],
    },
  ],
});

export default router;
