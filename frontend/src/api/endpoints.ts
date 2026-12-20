import apiClient from "./client";

export const api = {
  // 总览与数据统计
  getOverview: () => apiClient.get("/analytics/overview"),
  listStats: () => apiClient.get("/analytics/stats"),
  createStat: (data: Record<string, unknown>) => apiClient.post("/analytics/stats", data),

  // 设备集群与群控（DeviceFarmer STF + uiautomator2）
  listDevices: (marketGroup?: string) =>
    apiClient.get("/devices", { params: marketGroup ? { market_group: marketGroup } : {} }),
  createDevice: (data: Record<string, unknown>) => apiClient.post("/devices", data),
  deleteDevice: (id: number) => apiClient.delete(`/devices/${id}`),
  scanAdbDevices: () => apiClient.post("/devices/scan-adb"),
  adbConnectWifi: (data: { address: string; pair_address?: string; pair_code?: string }) =>
    apiClient.post("/devices/adb-connect", data),
  syncStfDevices: () => apiClient.post("/devices/sync-stf"),
  claimStfDevice: (serial: string) => apiClient.post(`/devices/${serial}/stf/claim`),
  releaseStfDevice: (serial: string) => apiClient.post(`/devices/${serial}/stf/release`),
  getU2Info: (serial: string) => apiClient.get(`/devices/${serial}/u2/info`),
  getU2Screenshot: (serial: string) => apiClient.get(`/devices/${serial}/u2/screenshot`),
  runU2Steps: (serial: string, steps: Record<string, unknown>[], use_stf = false) =>
    apiClient.post(`/devices/${serial}/u2/run-steps`, { steps, use_stf }),
  batchAction: (data: { serials: string[]; action: string; params?: Record<string, unknown> }) =>
    apiClient.post("/devices/batch-action", data),
  startScrcpy: (serial: string) => apiClient.post(`/devices/${serial}/scrcpy/start`),

  // 账号矩阵管理
  listAccounts: () => apiClient.get("/accounts"),
  createAccount: (data: Record<string, unknown>) => apiClient.post("/accounts", data),
  deleteAccount: (id: number) => apiClient.delete(`/accounts/${id}`),

  // Redis 任务调度
  listTasks: () => apiClient.get("/tasks"),
  getQueueStatus: () => apiClient.get("/tasks/queue/status"),
  createTask: (data: Record<string, unknown>) => apiClient.post("/tasks", data),

  // 精选联盟：商品与素材
  listProducts: () => apiClient.get("/affiliate/products"),
  createProduct: (data: Record<string, unknown>) => apiClient.post("/affiliate/products", data),
  listMaterials: () => apiClient.get("/affiliate/materials"),
  createMaterial: (data: Record<string, unknown>) => apiClient.post("/affiliate/materials", data),
};
