export type ProviderId = 'claude' | 'codex'

export type ProviderStatus =
  | 'ok'
  | 'disabled'
  | 'auth_missing'
  | 'auth_expired'
  | 'unauthorized'
  | 'rate_limited'
  | 'unreachable'
  | 'unexpected_shape'
  | 'error'

export type PlanTier = 'pro' | 'max5' | 'max20'

export type SourceKind = 'api' | 'logs' | 'cli' | 'demo' | 'none'

export interface UsageWindow {
  key: string
  label: string
  used_percent: number
  remaining_percent: number
  resets_at: string | null
  window_minutes: number | null
  primary: boolean
}

/** Wessen Kontingent eine Kachel zeigt, wenn ein Anbieter mehrere Logins hat. */
export interface AccountInfo {
  /** Account-UUID des Anbieters – stabil über Neustarts. */
  id: string
  /** Kurzname, z. B. `mackone` aus `~/.claude-mackone`. */
  name: string
  email: string | null
}

export interface ProviderUsage {
  id: ProviderId
  name: string
  /** `null` bei Anbietern mit nur einem Login (Codex). */
  account: AccountInfo | null
  plan: string | null
  /** Claude only, and only when the credential names a known tier. */
  tier: PlanTier | null
  windows: UsageWindow[]
  source: SourceKind
  status: ProviderStatus
  /** Klartext für Diagnose – angezeigt wird die Übersetzung von `status`. */
  message: string | null
  /** Zeitpunkt dieser Werte – bei `stale` älter als der letzte Poll. */
  fetched_at: string
  /** Werte stammen aus dem letzten geglückten Abruf. */
  stale: boolean
  /** Warum der frische Abruf scheiterte – Klartext für Diagnose. */
  warning: string | null
  /** Status des gescheiterten Abrufs, damit der Grund übersetzt werden kann. */
  warning_status: ProviderStatus | null
  retry_after_seconds: number | null
}

export interface UsageResponse {
  generated_at: string
  poll_interval_seconds: number
  demo_mode: boolean
  providers: ProviderUsage[]
}

export interface TokenTotals {
  input_tokens: number
  output_tokens: number
  cache_write_tokens: number
  cache_read_tokens: number
}

export type LogGroupBy = 'day' | 'project' | 'model' | 'provider'

export interface LogBucket {
  key: string
  label: string
  provider: ProviderId
  messages: number
  totals: TokenTotals
}

/** Eine Zelle des Wochenrasters: Wochentag (0 = Montag) × Stunde. */
export interface ActivityCell {
  weekday: number
  hour: number
  messages: number
  tokens: number
}

export interface LogInsights {
  sessions: number
  messages: number
  active_days: number
  current_streak: number
  longest_streak: number
  peak_hour: number | null
  top_model: string | null
  top_model_messages: number
  /** Nur belegte Zellen – das Raster wird in der Oberfläche aufgefüllt. */
  activity: ActivityCell[]
}

export interface LogSummary {
  since: string
  days: number
  group_by: LogGroupBy
  scanned_files: number
  skipped_lines: number
  totals: TokenTotals
  buckets: LogBucket[]
  insights: LogInsights
}

export interface HealthResponse {
  status: 'ok'
  version: string
  demo_mode: boolean
  loopback_only: boolean
  last_poll_at: string | null
  last_poll_error: string | null
  sources: Record<string, boolean>
}

export interface WeatherReport {
  /** Stadtname aus der Ortung; leer, wenn nur Koordinaten bekannt sind. */
  place: string
  temperature: number
  /** Gefühlte Temperatur – bei Wind und Frost der ehrlichere Wert. */
  feels_like: number | null
  /** Tageshöchstwert (tagsüber). */
  day_high: number | null
  /** Tagestiefstwert (nachts). */
  day_low: number | null
  /** WMO-Wettercode, siehe `weatherLook()`. */
  weather_code: number
  is_day: boolean
  observed_at: string
}

export const serviceLevelList = ['ok', 'maintenance', 'degraded', 'outage'] as const
export type ServiceLevel = (typeof serviceLevelList)[number]

export type ComponentState =
  | 'operational'
  | 'under_maintenance'
  | 'degraded_performance'
  | 'partial_outage'
  | 'major_outage'

export interface ServiceIncident {
  /** Titel im Original der Statusseite (englisch) – übersetzt wird er nicht. */
  name: string
  /** investigating · identified · monitoring · resolved */
  status: string
  /** none · minor · major · critical */
  impact: string
  started_at: string
  resolved_at: string | null
  url: string
  components: string[]
}

export interface ServiceStatus {
  provider: ProviderId
  level: ServiceLevel
  /** Nur was das Arbeiten hier betrifft – bei Claude Code, API und claude.ai, bei Codex CLI und Login. */
  components: Array<{ name: string; status: ComponentState }>
  /** Offene Störungen, die hier etwas ausmachen. */
  incidents: ServiceIncident[]
  maintenance: { name: string; status: string; scheduled_for: string } | null
  /** Die zuletzt behobene Störung, solange sie frisch ist. */
  recently_resolved: ServiceIncident | null
  fetched_at: string
  /** Die Statusseite antwortet seit über zehn Minuten nicht. */
  stale: boolean
  page_url: string
}

export interface ServiceStatusResponse {
  /** Ein Eintrag je Anbieter, dessen Statusseite schon einmal geantwortet hat. */
  providers: ServiceStatus[]
}

export interface CpuStats {
  load_percent: number
  /** Not readable on Windows without admin rights or a sensor driver. */
  temperature_c: number | null
  power_w: number | null
}

export interface GpuStats {
  name: string
  load_percent: number
  temperature_c: number | null
  power_w: number | null
}

export interface SystemStats {
  cpu: CpuStats
  /** `null` without an NVIDIA GPU or when `nvidia-smi` fails. */
  gpu: GpuStats | null
  memory: { used_bytes: number; total_bytes: number }
  captured_at: string
}

export type PlaybackStatus = 'playing' | 'paused' | 'stopped'

export type MediaAction = 'play_pause' | 'next' | 'previous' | 'toggle_shuffle' | 'cycle_repeat'

export const repeatModeList = ['off', 'all', 'one'] as const
/** Spotify's names: `all` repeats the playlist or album, `one` the track. */
export type RepeatMode = (typeof repeatModeList)[number]

/** What a media app (usually Spotify) reports to Windows' media controls. */
export interface MediaSession {
  app_id: string
  app_name: string
  title: string
  artist: string
  album: string | null
  status: PlaybackStatus
  position_seconds: number | null
  duration_seconds: number | null
  /** While playing, the client extrapolates the position from here. */
  position_updated_at: string | null
  shuffle: boolean | null
  /** `null` when the app offers no repeat. */
  repeat: RepeatMode | null
  /** Changes with the cover image; goes into the cover URL to bust caches. */
  cover_version: string | null
}

export interface MediaResponse {
  session: MediaSession | null
}

export type AirPodsStatus =
  | 'unsupported'
  | 'disabled'
  | 'missing_keys'
  | 'invalid_config'
  | 'unavailable'
  | 'waiting'
  | 'seen'
  | 'away'

export interface BatteryLevel {
  percent: number
  is_charging: boolean
}

export interface AirPodsReading {
  status: AirPodsStatus
  left: BatteryLevel | null
  right: BatteryLevel | null
  case: BatteryLevel | null
  /** Last advert from the own AirPods that reported a level. */
  last_seen_at: string | null
}

export interface DeviceBattery {
  name: string
  percent: number
}

export interface BatteryResponse {
  airpods: AirPodsReading
  devices: DeviceBattery[]
}
