window.DrumPages = window.DrumPages || {};

function phaseChunks(head) {
  if (!head) return [];
  const chunks = [];
  for (let index = 0; index < head.length; index += 8) {
    chunks.push(head.slice(index, index + 8));
  }
  return chunks;
}

window.DrumPages.PreviewPage = {
  props: ["token", "active"],
  data: function () {
    return {
      raw: "",
      report: null,
      would: "",
      message: "",
      busy: false,
    };
  },
  computed: {
    chunks: function () {
      const wire = this.report && this.report.wire;
      return phaseChunks(wire && (wire.dynamic_stuffed || wire.stream_head));
    },
    cuts: function () {
      return (this.report && this.report.cut_watch) || [];
    },
    deliverable: function () {
      return this.would === "folio";
    },
  },
  watch: {
    active: function (value) {
      if (!value) return;
      const draft = sessionStorage.getItem("drumcan_draft");
      if (draft && !this.raw) this.raw = JSON.stringify(JSON.parse(draft), null, 2);
    },
  },
  methods: {
    async decode() {
      this.busy = true;
      this.message = "";
      let body;
      try {
        body = JSON.parse(this.raw);
      } catch (error) {
        this.busy = false;
        this.message = "预览文本不是合法的报文";
        return;
      }
      const result = await window.DrumApi("/api/preview", {
        method: "POST",
        body: JSON.stringify(body),
      }, this.token);
      this.busy = false;
      if (result.status !== 200) {
        this.message = (result.data && result.data.message) || "预览失败";
        this.report = null;
        return;
      }
      this.report = result.data.report;
      this.would = result.data.would;
    },
  },
  template: `
    <section class="preview">
      <h2>帧解码预览</h2>
      <p>预览只解释这一帧，不写正式册，也不进废帧匣。</p>
      <textarea v-model="raw" class="mono" style="width:100%; min-height:140px"></textarea>
      <div class="row-actions">
        <button class="solid" type="button" @click="decode" :disabled="busy">解码</button>
      </div>
      <p v-if="message" class="banner bad">{{ message }}</p>
      <div v-if="report" class="grid-2" style="margin-top:14px">
        <article class="card">
          <h3>处置</h3>
          <p v-if="!deliverable" class="banner bad">
            不可交割：若落库将是 {{ would }}，此帧没有正式录包资格
          </p>
          <p v-else class="banner">可交割：若落库将是 {{ would }}</p>
          <p>若落库将是 {{ would }} 。原因 {{ report.reasons.length ? report.reasons.map(item => item.text).join("；") : "没有" }}</p>
          <p>干净：{{ report.clean ? "是" : "否" }}　电控：{{ report.ecu_name || "未填" }}</p>
        </article>
        <article class="card">
          <h3>仲裁</h3>
          <p class="mono">{{ report.arbitration.hex }} · {{ report.arbitration.band }}</p>
          <p class="bits">{{ report.arbitration.bits }}</p>
        </article>
        <article class="card">
          <h3>长度码</h3>
          <p>{{ report.dlc.detail }}</p>
        </article>
        <article class="card">
          <h3>速率与错误指示</h3>
          <p :class="{ bad: report.brs && !report.brs.consistent }">
            {{ report.brs.phase_text }}。{{ report.brs.rate_text }}
            <span v-if="report.brs && !report.brs.consistent" class="banner bad" style="display:inline-block">
              切换位改口：控制场 {{ report.brs.control }} / 数据场 {{ report.brs.data_phase }}
            </span>
          </p>
          <p>错误指示：{{ report.esi.meaning }}　登记：{{ report.esi.registry || "无" }}</p>
        </article>
        <article class="card">
          <h3>校核与填充</h3>
          <p v-if="report.wire">位数 {{ report.wire.bit_length }}，填充 {{ report.wire.stuff_count }}，校核 {{ report.wire.crc_hex }}（{{ report.wire.crc_width }} 位）</p>
          <p v-else>这一帧还组不成位流。</p>
        </article>
        <article class="card">
          <h3>序号</h3>
          <p>关系 {{ report.sequence.relation }}　回绕 {{ report.sequence.wrap ? "是" : "否" }}</p>
          <p>过滤命中：{{ report.filter_hits.join("、") || "无" }}</p>
        </article>
      </div>
      <div v-if="chunks.length" class="card" style="margin-top:12px">
        <h3>动态区前段</h3>
        <p class="bits"><span v-for="(chunk, index) in chunks" :key="index">{{ chunk }} </span></p>
      </div>
      <div v-if="cuts.length" class="card" style="margin-top:12px">
        <h3>切口观察 · 武装 {{ report.armed_cuts }}</h3>
        <table>
          <thead><tr><th>序</th><th>名称</th><th>观察</th></tr></thead>
          <tbody>
            <tr v-for="cut in cuts" :key="cut.cut">
              <td>{{ cut.cut }}</td>
              <td>{{ cut.title }}</td>
              <td class="mono">{{ cut.armed ? "武装" : "未武装" }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  `,
};
