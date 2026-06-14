<template>
  <div class="flex h-screen">
    <!-- Sidebar -->
    <div class="w-72 bg-gray-900 p-4 flex flex-col gap-3 border-r border-gray-800 overflow-y-auto">
      <h1 class="text-lg font-bold text-cyan-400">地震波形 P/S 波分析</h1>

      <div>
        <label class="block bg-cyan-500 text-black text-center py-2 rounded cursor-pointer hover:bg-cyan-400 text-sm font-medium">
          上传 SAC/miniSEED
          <input type="file" @change="onUpload" class="hidden" />
        </label>
      </div>
      <button @click="store.loadMockData()" class="bg-gray-800 py-2 rounded text-sm hover:bg-gray-700">
        加载模拟数据
      </button>

      <!-- STA/LTA Parameters -->
      <div class="bg-gray-800 rounded-xl p-3 space-y-2">
        <h3 class="text-cyan-300 font-bold text-sm">STA/LTA 参数</h3>
        <div>
          <label class="text-gray-400 text-xs">STA 窗口: {{ store.staWindow.toFixed(1) }}s</label>
          <input type="range" v-model.number="store.staWindow" min="0.5" max="5" step="0.1" class="w-full" />
        </div>
        <div>
          <label class="text-gray-400 text-xs">LTA 窗口: {{ store.ltaWindow.toFixed(1) }}s</label>
          <input type="range" v-model.number="store.ltaWindow" min="5" max="30" step="0.5" class="w-full" />
        </div>
        <div>
          <label class="text-gray-400 text-xs">触发阈值: {{ store.threshold.toFixed(1) }}</label>
          <input type="range" v-model.number="store.threshold" min="1" max="10" step="0.5" class="w-full" />
        </div>
        <button @click="runPick" class="w-full bg-cyan-600 py-2 rounded text-sm hover:bg-cyan-500">
          运行自动拾取
        </button>
      </div>

      <!-- Picks -->
      <div class="bg-gray-800 rounded-xl p-3">
        <h3 class="text-cyan-300 font-bold text-sm mb-2">震相拾取结果</h3>
        <div v-for="p in store.picks" :key="p.id" class="flex justify-between bg-gray-700 rounded p-2 mb-1 text-sm">
          <span :class="p.type === 'P' ? 'text-red-400' : 'text-blue-400'">{{ p.type }} 波</span>
          <span>{{ p.time.toFixed(2) }}s</span>
          <span class="text-gray-400">{{ (p.confidence * 100).toFixed(0) }}%</span>
        </div>
        <div v-if="!store.picks.length" class="text-gray-600 text-xs">加载数据后运行拾取</div>
      </div>

      <!-- Stations -->
      <div class="bg-gray-800 rounded-xl p-3">
        <h3 class="text-cyan-300 font-bold text-sm mb-2">台站分布 <span class="text-gray-500">(点击选择)</span></h3>
        <div v-for="s in store.stations" :key="s.id"
          @click="store.selectedStation = s"
          class="bg-gray-700 rounded p-2 mb-1 text-sm cursor-pointer hover:bg-gray-600"
          :class="store.selectedStation?.id === s.id ? 'ring-1 ring-cyan-500' : ''">
          {{ s.name }} <span class="text-gray-400 text-xs">({{ s.latitude.toFixed(1) }}, {{ s.longitude.toFixed(1) }})</span>
        </div>
        <div v-if="store.selectedStation" class="text-xs text-cyan-400 mt-1">
          已选择: {{ store.selectedStation.name }}
        </div>
      </div>

      <!-- Events -->
      <div class="bg-gray-800 rounded-xl p-3">
        <h3 class="text-cyan-300 font-bold text-sm mb-2">地震事件目录 <span class="text-gray-500">(点击选择)</span></h3>
        <div v-for="e in store.events" :key="e.id"
          @click="store.selectedEvent = e"
          class="bg-gray-700 rounded p-2 mb-1 text-xs cursor-pointer hover:bg-gray-600"
          :class="store.selectedEvent?.id === e.id ? 'ring-1 ring-cyan-500' : ''">
          M{{ e.magnitude }} {{ e.location }}
          <div class="text-gray-500">深度 {{ e.depth }}km | {{ e.originTime.slice(0, 16) }}</div>
        </div>
        <div v-if="store.selectedEvent" class="text-xs text-cyan-400 mt-1">
          已选择: M{{ store.selectedEvent.magnitude }} {{ store.selectedEvent.location }}
        </div>
      </div>

      <!-- Generate Report -->
      <div class="bg-gradient-to-br from-purple-900/50 to-gray-800 rounded-xl p-3 border border-purple-500/30">
        <h3 class="text-purple-300 font-bold text-sm mb-2">分析报告</h3>
        <p class="text-xs text-gray-400 mb-2">
          {{ store.canGenerateReport ? '数据已就绪，可以生成分析报告' : '请先加载波形、完成拾取并选择台站' }}
        </p>
        <button 
          @click="generateReport"
          :disabled="!store.canGenerateReport || store.isGeneratingReport"
          class="w-full bg-purple-600 py-2 rounded text-sm hover:bg-purple-500 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2">
          <svg v-if="store.isGeneratingReport" class="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 5H0v4z"></path>
          </svg>
          {{ store.isGeneratingReport ? '生成中...' : '生成分析报告' }}
        </button>
        <button 
          v-if="store.report"
          @click="store.clearReport()"
          class="w-full mt-2 bg-gray-700 py-2 rounded text-sm hover:bg-gray-600 text-gray-300">
          关闭报告
        </button>
      </div>
    </div>

    <!-- Main: Waveform Charts or Report -->
    <div class="flex-1 flex flex-col gap-2 p-4 overflow-y-auto">
      <div v-if="store.report" class="mb-2">
        <div class="flex gap-2 mb-3">
          <button 
            @click="activeTab = 'waveform'"
            :class="activeTab === 'waveform' ? 'bg-cyan-600 text-white' : 'bg-gray-800 text-gray-400 hover:bg-gray-700'"
            class="px-4 py-2 rounded-lg text-sm font-medium transition-colors">
            波形视图
          </button>
          <button 
            @click="activeTab = 'report'"
            :class="activeTab === 'report' ? 'bg-purple-600 text-white' : 'bg-gray-800 text-gray-400 hover:bg-gray-700'"
            class="px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-2">
            分析报告
            <span class="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
          </button>
        </div>
      </div>

      <template v-if="!store.report || activeTab === 'waveform'">
        <WaveformChart v-if="store.waveform" />
        <div v-else class="flex-1 flex items-center justify-center text-gray-600">
          请上传数据或加载模拟波形
        </div>
      </template>

      <AnalysisReport v-if="store.report && activeTab === 'report'" :report="store.report" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useSeismicStore } from './store/seismic'
import WaveformChart from './components/WaveformChart.vue'
import AnalysisReport from './components/AnalysisReport.vue'

const store = useSeismicStore()
const activeTab = ref<'waveform' | 'report'>('report')

function onUpload(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) store.uploadAndAnalyze(file)
}

function runPick() {
  store.picks = store.staLtaPicking()
}

async function generateReport() {
  await store.generateReport()
  if (store.report) {
    activeTab.value = 'report'
  }
}
</script>
