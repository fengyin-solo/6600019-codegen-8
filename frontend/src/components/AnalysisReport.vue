<template>
  <div class="bg-gray-900 rounded-xl p-5 text-gray-200">
    <div class="flex items-center justify-between mb-5">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 bg-gradient-to-br from-cyan-500 to-blue-600 rounded-lg flex items-center justify-center">
          <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        </div>
        <div>
          <h2 class="text-lg font-bold text-cyan-400">地震波形分析报告</h2>
          <p class="text-xs text-gray-500">报告编号: {{ report.reportId }}</p>
        </div>
      </div>
      <div class="text-right">
        <p class="text-xs text-gray-400">生成时间</p>
        <p class="text-sm font-mono">{{ formatTime(report.generatedAt) }}</p>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-5">
      <div class="bg-gray-800 rounded-xl p-4">
        <div class="flex items-center gap-2 mb-3">
          <div class="w-2 h-2 bg-red-500 rounded-full animate-pulse"></div>
          <h3 class="font-bold text-red-400">地震事件摘要</h3>
        </div>
        <div class="space-y-2 text-sm">
          <div class="flex justify-between">
            <span class="text-gray-400">事件位置</span>
            <span class="font-medium">{{ report.eventSummary.event.location }}</span>
          </div>
          <div class="flex justify-between">
            <span class="text-gray-400">发震时刻</span>
            <span class="font-mono text-sm">{{ formatTime(report.eventSummary.event.originTime) }}</span>
          </div>
          <div class="flex justify-between items-center">
            <span class="text-gray-400">震级</span>
            <div class="flex items-center gap-2">
              <span class="text-xl font-bold text-red-400">M{{ report.eventSummary.event.magnitude.toFixed(1) }}</span>
              <span class="text-xs bg-red-500/20 text-red-400 px-2 py-0.5 rounded">{{ report.eventSummary.magnitudeClass }}</span>
            </div>
          </div>
          <div class="flex justify-between">
            <span class="text-gray-400">震源深度</span>
            <div class="flex items-center gap-2">
              <span class="font-medium">{{ report.eventSummary.event.depth.toFixed(1) }} km</span>
              <span class="text-xs bg-orange-500/20 text-orange-400 px-2 py-0.5 rounded">{{ report.eventSummary.depthClass }}</span>
            </div>
          </div>
          <div v-if="report.eventSummary.estimatedLocalMagnitude" class="flex justify-between">
            <span class="text-gray-400">估算地方震级</span>
            <span class="font-medium">ML {{ report.eventSummary.estimatedLocalMagnitude.toFixed(1) }}</span>
          </div>
        </div>
      </div>

      <div class="bg-gray-800 rounded-xl p-4">
        <div class="flex items-center gap-2 mb-3">
          <div class="w-2 h-2 bg-cyan-500 rounded-full"></div>
          <h3 class="font-bold text-cyan-400">台站信息</h3>
        </div>
        <div class="space-y-2 text-sm">
          <div class="flex justify-between">
            <span class="text-gray-400">台站代码</span>
            <span class="font-bold text-cyan-300">{{ report.stationSummary.station.name }}</span>
          </div>
          <div class="flex justify-between">
            <span class="text-gray-400">台站坐标</span>
            <span class="font-mono text-sm">{{ report.stationSummary.station.latitude.toFixed(3) }}°N, {{ report.stationSummary.station.longitude.toFixed(3) }}°E</span>
          </div>
          <div class="flex justify-between">
            <span class="text-gray-400">海拔</span>
            <span class="font-medium">{{ report.stationSummary.station.elevation }} m</span>
          </div>
          <div v-if="report.stationSummary.distanceDeg" class="flex justify-between">
            <span class="text-gray-400">震中距</span>
            <span class="font-medium">{{ report.stationSummary.distanceDeg.toFixed(3) }}° ({{ report.estimatedDistanceKm?.toFixed(1) }} km)</span>
          </div>
          <div v-if="report.stationSummary.azimuth" class="flex justify-between">
            <span class="text-gray-400">方位角</span>
            <span class="font-medium">{{ report.stationSummary.azimuth.toFixed(1) }}°</span>
          </div>
        </div>
      </div>
    </div>

    <div class="bg-gray-800 rounded-xl p-4 mb-5">
      <div class="flex items-center gap-2 mb-3">
        <div class="w-2 h-2 bg-yellow-500 rounded-full"></div>
        <h3 class="font-bold text-yellow-400">震相到时</h3>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="text-gray-400 border-b border-gray-700">
              <th class="text-left py-2 px-3">震相</th>
              <th class="text-left py-2 px-3">到时</th>
              <th class="text-left py-2 px-3">置信度</th>
              <th class="text-left py-2 px-3">拾取方法</th>
              <th class="text-left py-2 px-3">说明</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="arr in report.stationSummary.arrivals" :key="arr.phaseType" class="border-b border-gray-700/50 hover:bg-gray-700/30">
              <td class="py-2 px-3">
                <span :class="arr.phaseType === 'P' ? 'text-red-400' : 'text-blue-400'" class="font-bold">{{ arr.phaseType }} 波</span>
              </td>
              <td class="py-2 px-3 font-mono">{{ arr.arrivalTime.toFixed(2) }} s</td>
              <td class="py-2 px-3">
                <div class="flex items-center gap-2">
                  <div class="w-20 h-2 bg-gray-700 rounded-full overflow-hidden">
                    <div class="h-full bg-gradient-to-r from-cyan-500 to-green-500 rounded-full" :style="{ width: (arr.confidence * 100) + '%' }"></div>
                  </div>
                  <span class="text-xs">{{ (arr.confidence * 100).toFixed(0) }}%</span>
                </div>
              </td>
              <td class="py-2 px-3 text-gray-400">{{ arr.method }}</td>
              <td class="py-2 px-3 text-gray-300 text-xs">{{ arr.description }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="report.sPInterval" class="mt-3 pt-3 border-t border-gray-700 flex items-center justify-between">
        <span class="text-gray-400 text-sm">S-P 到时差</span>
        <div class="flex items-center gap-3">
          <span class="font-bold text-cyan-300">{{ report.sPInterval.toFixed(2) }} s</span>
          <span class="text-xs text-gray-500">→ 估算震中距</span>
          <span class="font-bold text-green-400">{{ report.estimatedDistanceKm?.toFixed(1) }} km</span>
        </div>
      </div>
    </div>

    <div class="bg-gray-800 rounded-xl p-4 mb-5">
      <div class="flex items-center gap-2 mb-3">
        <div class="w-2 h-2 bg-green-500 rounded-full"></div>
        <h3 class="font-bold text-green-400">波形质量评估</h3>
      </div>
      <div class="grid grid-cols-3 gap-4">
        <div class="text-center">
          <div class="text-3xl font-bold text-green-400">{{ report.waveformQuality.snr.toFixed(1) }}</div>
          <div class="text-xs text-gray-400 mt-1">信噪比 (dB)</div>
          <div class="mt-2 w-full h-2 bg-gray-700 rounded-full overflow-hidden">
            <div :class="getQualityColor(report.waveformQuality.qualityLevel)" class="h-full rounded-full transition-all" :style="{ width: Math.min(report.waveformQuality.snr * 10, 100) + '%' }"></div>
          </div>
        </div>
        <div class="text-center">
          <div class="text-3xl font-bold text-cyan-400">{{ report.waveformQuality.signalDuration.toFixed(1) }}</div>
          <div class="text-xs text-gray-400 mt-1">信号持续时间 (s)</div>
        </div>
        <div class="text-center">
          <div :class="getQualityTextClass(report.waveformQuality.qualityLevel)" class="text-xl font-bold capitalize">{{ getQualityLabel(report.waveformQuality.qualityLevel) }}</div>
          <div class="text-xs text-gray-400 mt-1">质量等级</div>
        </div>
      </div>
    </div>

    <div class="bg-gray-800 rounded-xl p-4">
      <div class="flex items-center gap-2 mb-4">
        <div class="w-2 h-2 bg-purple-500 rounded-full"></div>
        <h3 class="font-bold text-purple-400">关键结论</h3>
      </div>
      <div class="space-y-3">
        <div v-for="(conclusion, idx) in sortedConclusions" :key="idx" class="flex gap-3 p-3 rounded-lg" :class="getConclusionBg(conclusion.priority)">
          <div class="flex-shrink-0 mt-0.5">
            <div :class="getPriorityIconBg(conclusion.priority)" class="w-6 h-6 rounded-full flex items-center justify-center">
              <span v-if="conclusion.priority === 'high'" class="text-white text-xs">!</span>
              <span v-else-if="conclusion.priority === 'medium'" class="text-white text-xs">i</span>
              <span v-else class="text-white text-xs">·</span>
            </div>
          </div>
          <div class="flex-1">
            <div class="font-bold text-sm mb-0.5" :class="getPriorityTextColor(conclusion.priority)">{{ conclusion.title }}</div>
            <div class="text-sm text-gray-300 leading-relaxed">{{ conclusion.content }}</div>
          </div>
        </div>
      </div>
    </div>

    <div class="mt-5 pt-4 border-t border-gray-700 flex items-center justify-between text-xs text-gray-500">
      <div class="flex items-center gap-4">
        <span>STA 窗口: {{ report.processingParams.staWindow.toFixed(1) }}s</span>
        <span>LTA 窗口: {{ report.processingParams.ltaWindow.toFixed(1) }}s</span>
        <span>触发阈值: {{ report.processingParams.threshold.toFixed(1) }}</span>
      </div>
      <span>地震波形分析系统 v1.0</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { AnalysisReport } from '../types'

const props = defineProps<{
  report: AnalysisReport
}>()

const sortedConclusions = computed(() => {
  const priorityOrder = { high: 0, medium: 1, low: 2 } as const
  return [...props.report.conclusions].sort((a, b) => 
    priorityOrder[a.priority] - priorityOrder[b.priority]
  )
})

function formatTime(isoString: string | undefined | null): string {
  if (!isoString || typeof isoString !== 'string' || isoString.trim() === '') {
    return '--'
  }
  const trimmed = isoString.trim()
  let date: Date
  if (trimmed.includes('T') || trimmed.includes('-')) {
    date = new Date(trimmed)
  } else {
    const parsedNum = Number(trimmed)
    if (!isNaN(parsedNum) && parsedNum > 0) {
      date = new Date(parsedNum)
    } else {
      return '--'
    }
  }
  if (isNaN(date.getTime())) {
    return '--'
  }
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

function getQualityLabel(level: string): string {
  const labels: Record<string, string> = {
    excellent: '优秀',
    good: '良好',
    fair: '一般',
    poor: '较差'
  }
  return labels[level] || level
}

function getQualityColor(level: string): string {
  const colors: Record<string, string> = {
    excellent: 'bg-gradient-to-r from-green-500 to-emerald-400',
    good: 'bg-gradient-to-r from-cyan-500 to-blue-400',
    fair: 'bg-gradient-to-r from-yellow-500 to-orange-400',
    poor: 'bg-gradient-to-r from-red-500 to-rose-400'
  }
  return colors[level] || 'bg-gray-500'
}

function getQualityTextClass(level: string): string {
  const classes: Record<string, string> = {
    excellent: 'text-green-400',
    good: 'text-cyan-400',
    fair: 'text-yellow-400',
    poor: 'text-red-400'
  }
  return classes[level] || 'text-gray-400'
}

function getConclusionBg(priority: string): string {
  const bgs: Record<string, string> = {
    high: 'bg-red-500/10 border border-red-500/30',
    medium: 'bg-yellow-500/10 border border-yellow-500/30',
    low: 'bg-gray-700/50 border border-gray-600/30'
  }
  return bgs[priority] || 'bg-gray-700/50'
}

function getPriorityIconBg(priority: string): string {
  const bgs: Record<string, string> = {
    high: 'bg-red-500',
    medium: 'bg-yellow-500',
    low: 'bg-gray-500'
  }
  return bgs[priority] || 'bg-gray-500'
}

function getPriorityTextColor(priority: string): string {
  const colors: Record<string, string> = {
    high: 'text-red-400',
    medium: 'text-yellow-400',
    low: 'text-gray-400'
  }
  return colors[priority] || 'text-gray-400'
}
</script>
