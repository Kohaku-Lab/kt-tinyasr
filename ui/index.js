import { computed, onUnmounted, ref, watch } from "vue"
import { ActionButton, SettingsGroup, SettingsRow, defineExtension, useLocale, useOwner } from "@kohakuterrarium/ui-sdk"

const POLL_MS = 1000
const base = (tag) => String(tag || "").toLowerCase().split("-")[0]
const megabytes = (bytes) => `${Math.round(bytes / 1e6)} MB`

/** The languages of TinyASR with their downloads, and whether it writes down what is said. */
const models = (kt) => ({
  components: { ActionButton, SettingsGroup, SettingsRow },
  setup() {
    const owner = useOwner()
    const locale = useLocale()
    const state = ref(null)
    const busy = ref(false)
    const wrong = ref("")
    watch(owner.state, (now) => now && (state.value = now), { immediate: true })

    const tag = computed(() => locale.value || "en")
    const names = computed(() => new Intl.DisplayNames([tag.value], { type: "language", fallback: "code" }))
    const nameOf = (code) => names.value.of(code === "no" ? "nb" : code)
    const title = (one) => one.languages.map(nameOf).join(/^(zh|ja)/.test(tag.value) ? "、" : ", ")
    const all = computed(() => state.value?.models || [])
    const there = computed(() => all.value.some((one) => one.status === "ready"))
    /** The word for how it stands with TinyASR. */
    const now = computed(() => (!state.value.runs_here ? "noProgram" : !there.value ? "none" : state.value.in_use ? "hears" : "hearsNot"))

    /** Those with the language of the page or of the browser, the first one with English, and what is there. */
    const yours = computed(() => {
      const wanted = [...new Set([tag.value, ...navigator.languages, "en"].map(base))]
      const first = new Set(wanted.map((code) => all.value.find((one) => one.languages.includes(code))?.id))
      return all.value.filter((one) => first.has(one.id) || one.status !== "absent" || one.done).sort((a, b) => rank(a, wanted) - rank(b, wanted))
    })
    const rank = (one, wanted) => {
      const at = wanted.findIndex((code) => one.languages.includes(code))
      return at < 0 ? wanted.length : at
    }
    const others = computed(() => all.value.filter((one) => !yours.value.includes(one)).sort((a, b) => title(a).localeCompare(title(b), tag.value)))
    const groups = computed(() => [["yours", yours.value], ["all", others.value]].filter(([, rows]) => rows.length))

    async function act(action, id) {
      busy.value = true
      wrong.value = ""
      try {
        state.value = await owner.call(action, { id })
      } catch (error) {
        wrong.value = kt.t("wrong", { error: error.message })
      } finally {
        busy.value = false
      }
    }

    let timer = null
    const fetching = computed(() => all.value.some((one) => one.status === "fetching"))
    watch(fetching, (now) => {
      clearInterval(timer)
      timer = now ? setInterval(() => owner.refresh(), POLL_MS) : null
    }, { immediate: true })
    onUnmounted(() => clearInterval(timer))

    const hintOf = (one) => {
      if (one.status === "fetching") return kt.t("arriving", { done: megabytes(one.done), size: megabytes(one.size) })
      return one.status === "ready" ? kt.t("ready") : megabytes(one.size)
    }
    const faultOf = (one) => (one.fault ? kt.t("failed", { error: one.fault }) : "")
    const about = computed(() => state.value && kt.t("licence", { licence: state.value.licence, page: state.value.page }))
    return { t: kt.t, state, busy, wrong, there, now, groups, title, hintOf, faultOf, act, about }
  },
  template: `
    <div v-if="state" style="display: flex; flex-direction: column; gap: 24px" data-test="tinyasr">
      <SettingsGroup>
        <SettingsRow title="TinyASR" :hint="t('lead')" :status="t(now)" :tone="now === 'hears' ? 'ok' : now === 'noProgram' ? 'warn' : 'muted'">
          <ActionButton v-if="there && !state.in_use && state.may_change" variant="primary" size="sm" :disabled="busy" data-test="tinyasr-use" @click="act('use')">{{ t("choose") }}</ActionButton>
        </SettingsRow>
        <SettingsRow v-if="wrong" title="" :status="wrong" tone="error" role="alert" />
      </SettingsGroup>
      <template v-if="state.runs_here">
        <SettingsGroup v-for="[key, rows] in groups" :key="key" :title="t(key)" :description="key === 'yours' ? about : ''">
          <SettingsRow v-for="one in rows" :key="one.id" :title="title(one)" :hint="hintOf(one)" :status="faultOf(one)" tone="error" inline :data-test="'tinyasr-' + one.id">
            <template v-if="state.may_change">
              <ActionButton v-if="one.status === 'fetching'" variant="ghost" size="sm" @click="act('stop', one.id)">{{ t("stop") }}</ActionButton>
              <ActionButton v-else-if="one.status === 'ready'" variant="ghost" size="sm" :disabled="busy" @click="act('remove', one.id)">{{ t("remove") }}</ActionButton>
              <ActionButton v-else size="sm" :disabled="busy" @click="act('fetch', one.id)">{{ t(one.done ? "resume" : "download") }}</ActionButton>
            </template>
          </SettingsRow>
        </SettingsGroup>
      </template>
    </div>
  `,
})

export default defineExtension((kt) => {
  kt.registerSettingsSection("models", models(kt))
})
