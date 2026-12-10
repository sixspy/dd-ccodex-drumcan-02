window.DrumApi = async function drumApi(path, options, token) {
  const headers = Object.assign({ "Content-Type": "application/json" }, (options && options.headers) || {});
  if (token) {
    headers.Authorization = "Bearer " + token;
  }
  const response = await fetch(path, {
    method: (options && options.method) || "GET",
    headers: headers,
    body: options && options.body ? options.body : undefined,
  });
  let data = {};
  try {
    data = await response.json();
  } catch (error) {
    data = { ok: false, message: "响应无法解析" };
  }
  return { status: response.status, data: data };
};

window.DrumPages = window.DrumPages || {};

window.DrumPages.LoginPage = {
  emits: ["enter"],
  data: function () {
    return {
      username: "can01",
      password: "can01",
      message: "",
      busy: false,
      focused: false,
    };
  },
  methods: {
    async submit() {
      this.busy = true;
      this.message = "";
      const result = await window.DrumApi("/api/session/login", {
        method: "POST",
        body: JSON.stringify({ username: this.username, password: this.password }),
      });
      this.busy = false;
      if (result.status !== 200 || !result.data.token) {
        this.message = (result.data && result.data.message) || "登录没有通过";
        return;
      }
      this.$emit("enter", result.data);
    },
  },
  template: `
    <div class="login-screen">
      <section class="instrument">
        <div class="face">
          <div class="drum"></div>
          <div class="led" :class="{ on: focused || busy }"></div>
          <p class="mono">CAN FD</p>
        </div>
        <form @submit.prevent="submit">
          <h2>鼓罐录包</h2>
          <p>车队灵活数据率帧进入正式册之前，先在这里登记值班员。</p>
          <label>工号 <input v-model="username" @focus="focused = true" autocomplete="username" /></label>
          <label>口令 <input v-model="password" type="password" @focus="focused = true" autocomplete="current-password" /></label>
          <div class="row-actions">
            <button class="solid" type="submit" :disabled="busy">进入录包</button>
          </div>
          <p class="banner bad" v-if="message">{{ message }}</p>
        </form>
      </section>
    </div>
  `,
};
