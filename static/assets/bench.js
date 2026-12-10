
const { createApp, ref, computed, onMounted } = Vue;
createApp({
  setup() {
    const token = ref(localStorage.getItem('dc_token') || '');
    const user = ref(null);
    const err = ref('');
    const username = ref('can01');
    const password = ref('can01');
    const folio = ref([]);
    const scrap = ref([]);
    const board = ref({});
    const preview = ref(null);
    const form = ref({
      channel: 'CH-A', fd: true, remote: false, extended: false,
      arbitration_hex: '123', dlc: 2, payload_hex: 'aabb',
      brs: 1, brs_data: 1, esi: 0, sequence: 1, idempotency_key: '', note: ''
    });
    const headers = () => ({ Authorization: 'Bearer ' + token.value, 'Content-Type': 'application/json' });
    async function api(path, opts = {}) {
      const res = await fetch('/api/bench' + path, { ...opts, headers: { ...headers(), ...(opts.headers || {}) } });
      if (!res.ok) throw new Error(await res.text());
      return res.json();
    }
    async function doLogin() {
      err.value = '';
      try {
        const data = await fetch('/api/bench/login', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username: username.value, password: password.value }),
        }).then(r => r.json());
        if (!data.token) throw new Error('登录失败');
        token.value = data.token;
        localStorage.setItem('dc_token', data.token);
        user.value = data;
        await refresh();
      } catch (e) { err.value = String(e.message || e); }
    }
    async function refresh() {
      if (!token.value) return;
      try {
        user.value = await api('/me');
        folio.value = (await api('/folio')).rows || [];
        scrap.value = (await api('/scrap')).rows || [];
        board.value = await api('/load');
      } catch (e) {
        token.value = '';
        localStorage.removeItem('dc_token');
      }
    }
    async function doPreview() {
      preview.value = await api('/preview', { method: 'POST', body: JSON.stringify(form.value) });
    }
    async function doIngest() {
      preview.value = await api('/ingest', { method: 'POST', body: JSON.stringify(form.value) });
      form.value.sequence = Number(form.value.sequence || 0) + 1;
      await refresh();
    }
    function logout() { token.value = ''; localStorage.removeItem('dc_token'); }
    const util = computed(() => {
      const ch = ((board.value && board.value.channels) || [])[0];
      return ch ? Number(ch.load_pct || 0) : 0;
    });
    const bytes = computed(() => {
      const hx = (form.value.payload_hex || '').replace(/\s+/g, '');
      const out = [];
      for (let i = 0; i + 1 < hx.length; i += 2) out.push(hx.slice(i, i + 2).toUpperCase());
      return out;
    });
    onMounted(refresh);
    return { token, user, err, username, password, folio, scrap, board, preview, form, util, bytes, doLogin, doPreview, doIngest, logout };
  },
  template: `
  <div v-if="!token" class="auth">
    <div class="auth-box">
      <h1>DRUMCAN</h1>
      <p>车队运维 · CAN FD 结构化录包台（非十六进制整包换皮）</p>
      <input v-model="username" placeholder="工号"/>
      <input v-model="password" type="password" placeholder="口令"/>
      <button class="act" @click="doLogin">进入录包台</button>
      <p class="err">{{ err }}</p>
    </div>
  </div>
  <div v-else class="bench">
    <div class="bar">
      <div class="brand">DRUMCAN 录包台</div>
      <div>值班 {{ user && user.display }}</div>
      <div>总线负载 {{ util }}%</div>
      <div class="load"><i :style="{width: Math.min(100, util) + '%'}"></i></div>
      <button class="act" @click="logout">退出</button>
    </div>
    <div class="work">
      <div class="card">
        <h2>CAN 帧投喂（字段制）</h2>
        <div class="grid2">
          <div><label>通道</label><input v-model="form.channel"/></div>
          <div><label>仲裁 ID 十六进制</label><input v-model="form.arbitration_hex"/></div>
          <div><label>DLC</label><input type="number" v-model.number="form.dlc"/></div>
          <div><label>序号</label><input type="number" v-model.number="form.sequence"/></div>
          <div><label>BRS</label><input type="number" v-model.number="form.brs"/></div>
          <div><label>ESI</label><input type="number" v-model.number="form.esi"/></div>
        </div>
        <label>载荷十六进制</label>
        <textarea rows="3" v-model="form.payload_hex"></textarea>
        <button class="act" @click="doPreview">只解码</button>
        <button class="act" @click="doIngest">写入录包</button>
      </div>
      <div class="card">
        <h2>帧解码预览 · 载荷字节格</h2>
        <div class="bytes"><div v-for="(b,i) in bytes" :key="i" class="byte" :class="{flag:i===0}">{{b}}</div></div>
        <pre class="meta" style="white-space:pre-wrap;font-size:12px;color:#8a9a8a">{{ preview ? JSON.stringify(preview, null, 2) : '' }}</pre>
      </div>
    </div>
    <div class="tables">
      <div class="card">
        <h2>正式录包册</h2>
        <table><tr><th>ID</th><th>仲裁</th><th>DLC</th><th>BRS</th><th>ECU</th></tr>
          <tr v-for="r in folio" :key="r.id"><td>{{r.id}}</td><td>{{r.arbitration_hex}}</td><td>{{r.dlc}}</td><td>{{r.brs}}</td><td>{{r.ecu_name}}</td></tr>
        </table>
      </div>
      <div class="card">
        <h2>废帧匣</h2>
        <table><tr><th>ID</th><th>摘要</th><th>时间</th></tr>
          <tr v-for="r in scrap" :key="r.id"><td>{{r.id}}</td><td>{{r.summary}}</td><td>{{r.wall_text}}</td></tr>
        </table>
      </div>
    </div>
  </div>`
}).mount('#app');
