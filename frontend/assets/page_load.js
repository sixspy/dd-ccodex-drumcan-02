window.DrumPages = window.DrumPages || {};

window.DrumPages.LoadPage = {
  props: ["token", "active"],
  data: function () {
    return {
      channels: [],
      windowMs: 1000,
      armed: 0,
      message: "",
    };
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
      const result = await window.DrumApi("/api/loadboard?window_ms=" + this.windowMs, {}, this.token);
      if (result.status !== 200) {
        this.message = "负载板没有取到数";
        return;
      }
      this.channels = result.data.channels || [];
      this.armed = result.data.armed_cuts || 0;
      this.message = "";
    },
    width(item) {
      const pct = Math.max(0, Math.min(item.load_pct, 100));
      return pct + "%";
    },
    mark(item) {
      return Math.max(0, Math.min(item.threshold_pct, 100)) + "%";
    },
  },
  template: `
    <section class="duct-wrap" style="padding:16px 18px 28px">
      <h2>总线负载板</h2>
      <p>灯色按占用时间除以窗口。越过门槛是越阈，不会再亮成平稳绿。</p>
      <div class="filters">
        <label>窗口毫秒 <input v-model.number="windowMs" type="number" min="100" /></label>
        <button class="line" type="button" @click="reload">重算</button>
        <span class="mono">切口武装 {{ armed }}</span>
      </div>
      <article v-for="item in channels" :key="item.channel" class="duct">
        <header>
          <strong>{{ item.channel }} · {{ item.note }}</strong>
          <span class="lamp" :class="item.tone">{{ item.lamp }} {{ item.load_pct }}%</span>
        </header>
        <div class="track">
          <div class="fill" :class="item.tone" :style="{ width: width(item) }"></div>
          <i class="mark" :style="{ left: mark(item) }"></i>
        </div>
        <p class="mono">
          门槛 {{ item.threshold_pct }}%　标称采样 {{ item.sample_nominal }}　数据采样 {{ item.sample_data }}
          · 标称位 {{ item.nom_bits }}　数据位 {{ item.dat_bits }}
        </p>
      </article>
      <p v-if="message" class="banner bad">{{ message }}</p>
    </section>
  `,
};
