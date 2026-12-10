window.DrumPages = window.DrumPages || {};

window.DrumPages.ScrapPage = {
  props: ["token", "active"],
  data: function () {
    return {
      rows: [],
      keyword: "",
      opened: null,
    };
  },
  computed: {
    shown: function () {
      const word = this.keyword.trim();
      if (!word) return this.rows;
      return this.rows.filter((row) => (row.summary || "").indexOf(word) >= 0 || row.channel.indexOf(word) >= 0);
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
      const result = await window.DrumApi("/api/scrap", {}, this.token);
      this.rows = (result.data && result.data.rows) || [];
    },
    async open(row) {
      const result = await window.DrumApi("/api/scrap/" + row.id, {}, this.token);
      this.opened = result.status === 200 ? result.data.row : null;
    },
  },
  template: `
    <section class="casket">
      <h2>废帧匣</h2>
      <p>这里只陈列被拒绝的帧。正式册的页不会混进来。</p>
      <div class="filters">
        <label>筛选 <input v-model="keyword" placeholder="原因或通道" /></label>
        <button class="line" type="button" @click="reload">刷新</button>
      </div>
      <table>
        <thead>
          <tr><th>时刻</th><th>通道</th><th>标识</th><th>序号</th><th>原因</th></tr>
        </thead>
        <tbody>
          <tr v-for="row in shown" :key="row.id" class="scrap-row" @click="open(row)">
            <td>{{ row.wall_text }}</td>
            <td>{{ row.channel }}</td>
            <td class="mono">{{ row.arbitration_hex }}</td>
            <td class="mono">{{ row.sequence }}</td>
            <td>{{ row.summary }}</td>
          </tr>
        </tbody>
      </table>
      <p v-if="!shown.length">匣中没有匹配的废帧。</p>
      <article v-if="opened" class="card" style="margin-top:12px">
        <h3>废帧 {{ opened.id }}</h3>
        <p v-for="hint in opened.hints" :key="hint.code">{{ hint.text }}。{{ hint.hint }}</p>
      </article>
    </section>
  `,
};
