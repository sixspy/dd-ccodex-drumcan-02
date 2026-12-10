window.DrumPages = window.DrumPages || {};

function emptyFeed() {
  return {
    channel: "CAN_A",
    arbitration_hex: "1A0",
    extended: false,
    brs: 1,
    brs_data: "",
    esi: 0,
    dlc: 8,
    payload_hex: "",
    remote: false,
    sequence: 13,
    ecu_name: "INV-A",
    nominal_bitrate: "",
    data_bitrate: "",
    crc_hex: "",
    raw_dyn_bits: "",
    fd: true,
  };
}

window.DrumPages.FeedPage = {
  props: ["token", "active"],
  data: function () {
    return {
      form: emptyFeed(),
      channels: [],
      ecus: [],
      filters: [],
      ladder: [],
      banner: "",
      bad: false,
      busy: false,
    };
  },
  computed: {
    channelEcus: function () {
      return this.ecus.filter((item) => item.channel === this.form.channel);
    },
    channelFilters: function () {
      return this.filters.filter((item) => item.channel === this.form.channel);
    },
    declared: function () {
      const row = this.ladder.find((item) => item.dlc === Number(this.form.dlc));
      return row ? row.payload_len : null;
    },
    actualBytes: function () {
      const hex = String(this.form.payload_hex || "").replace(/\s+/g, "");
      if (!hex) return 0;
      if (hex.length % 2) return null;
      return hex.length / 2;
    },
  },
  watch: {
    active: function (value) {
      if (value) this.reload();
    },
  },
  mounted: function () {
    this.reload();
  },
  methods: {
    async reload() {
      const headers = { token: this.token };
      const channels = await window.DrumApi("/api/registry/channels", {}, this.token);
      const ecus = await window.DrumApi("/api/registry/ecus", {}, this.token);
      const filters = await window.DrumApi("/api/registry/filters", {}, this.token);
      const ladder = await window.DrumApi("/api/registry/dlc-ladder", {}, this.token);
      this.channels = (channels.data && channels.data.channels) || [];
      this.ecus = (ecus.data && ecus.data.ecus) || [];
      this.filters = (filters.data && filters.data.filters) || [];
      this.ladder = (ladder.data && ladder.data.rows) || [];
      if (!this.channels.some((item) => item.name === this.form.channel) && this.channels[0]) {
        this.form.channel = this.channels[0].name;
      }
      void headers;
    },
    body() {
      const form = this.form;
      const payload = {
        channel: form.channel,
        arbitration_hex: form.arbitration_hex,
        extended: !!form.extended,
        brs: Number(form.brs),
        esi: Number(form.esi),
        dlc: Number(form.dlc),
        payload_hex: form.payload_hex,
        remote: !!form.remote,
        sequence: Number(form.sequence),
        ecu_name: form.ecu_name,
        fd: true,
      };
      if (form.brs_data !== "" && form.brs_data !== null) payload.brs_data = Number(form.brs_data);
      if (form.nominal_bitrate !== "") payload.nominal_bitrate = Number(form.nominal_bitrate);
      if (form.data_bitrate !== "") payload.data_bitrate = Number(form.data_bitrate);
      if (form.crc_hex) payload.crc_hex = form.crc_hex;
      if (form.raw_dyn_bits) payload.raw_dyn_bits = form.raw_dyn_bits;
      return payload;
    },
    async submit() {
      this.busy = true;
      const result = await window.DrumApi("/api/feed", {
        method: "POST",
        body: JSON.stringify(this.body()),
      }, this.token);
      this.busy = false;
      const data = result.data || {};
      this.bad = data.disposition === "scrap" || result.status !== 200;
      if (result.status !== 200) {
        this.banner = data.message || "投喂被拒绝";
        return;
      }
      if (data.disposition === "folio") {
        this.banner = "已写入正式录包册，册页 " + data.folio_id;
        this.form.sequence = Number(this.form.sequence) + 1;
      } else if (data.disposition === "retry") {
        this.banner = "重传只增加了次数，原册页 " + data.folio_id + " 的载荷没有被盖住";
      } else {
        const reasons = (data.report && data.report.reasons) || [];
        this.banner = "进入废帧匣：" + reasons.map((item) => item.text).join("；");
      }
    },
    toPreview() {
      sessionStorage.setItem("drumcan_draft", JSON.stringify(this.body()));
      if (window.DrumNav) window.DrumNav.go("preview");
    },
    useEcu(ecu) {
      this.form.ecu_name = ecu.ecu_name;
      this.form.arbitration_hex = ecu.arbitration_hex;
      this.form.extended = !!ecu.extended;
      this.form.channel = ecu.channel;
    },
  },
  template: `
    <section class="sheet">
      <form class="form" @submit.prevent="submit">
        <h2>CAN 帧投喂</h2>
        <label>通道
          <select v-model="form.channel">
            <option v-for="item in channels" :key="item.name" :value="item.name">{{ item.name }} · {{ item.note }}</option>
          </select>
        </label>
        <label>仲裁标识 <input v-model="form.arbitration_hex" class="mono" /></label>
        <label>扩展帧 <input type="checkbox" v-model="form.extended" /></label>
        <label>长度码
          <select v-model.number="form.dlc">
            <option v-for="row in ladder" :key="row.dlc" :value="row.dlc">{{ row.dlc }} → {{ row.payload_len }} 字节</option>
          </select>
        </label>
        <label>载荷 <textarea v-model="form.payload_hex" class="mono" placeholder="偶数字节的十六进制"></textarea></label>
        <label>速率切换 <select v-model.number="form.brs"><option :value="1">1 数据段升速</option><option :value="0">0 全程标称</option></select></label>
        <label>数据场切换 <input v-model="form.brs_data" placeholder="留空则与控制场相同" /></label>
        <label>错误指示 <select v-model.number="form.esi"><option :value="0">0 错误主动</option><option :value="1">1 错误被动</option></select></label>
        <label>远程请求 <input type="checkbox" v-model="form.remote" /></label>
        <label>总线序号 <input v-model.number="form.sequence" type="number" min="0" max="65535" /></label>
        <label>电控名称 <input v-model="form.ecu_name" /></label>
        <label>校核 <input v-model="form.crc_hex" class="mono" placeholder="留空则由录包计算" /></label>
        <p class="banner" :class="{ bad: actualBytes !== null && declared !== null && actualBytes !== declared }">
          长度码声明 {{ declared === null ? "无效" : declared + " 字节" }}，当前载荷 {{ actualBytes === null ? "还不是偶数字节" : actualBytes + " 字节" }}。
        </p>
        <div class="row-actions">
          <button class="solid" type="submit" :disabled="busy">写入判定</button>
          <button class="line" type="button" @click="toPreview">先看解码</button>
        </div>
        <p v-if="banner" class="banner" :class="{ bad: bad }">{{ banner }}</p>
      </form>
      <aside class="side">
        <h2>本通道登记</h2>
        <article v-for="ecu in channelEcus" :key="ecu.id" class="ecu">
          <button class="line" type="button" @click="useEcu(ecu)">{{ ecu.ecu_name }}</button>
          <span class="mono">{{ ecu.arbitration_hex }}</span>
          <span class="tag" :class="{ off: ecu.node_class !== 'active' }">{{ ecu.node_label }}</span>
        </article>
        <h2>过滤</h2>
        <article v-for="item in channelFilters" :key="item.id" class="ecu">
          <span>{{ item.label }}</span>
          <span class="mono">{{ item.id_hex }} / {{ item.mask_hex }}</span>
        </article>
      </aside>
    </section>
  `,
};
