const { createApp } = Vue;

createApp({
  components: {
    LoginPage: window.DrumPages.LoginPage,
    FeedPage: window.DrumPages.FeedPage,
    PreviewPage: window.DrumPages.PreviewPage,
    FolioPage: window.DrumPages.FolioPage,
    ScrapPage: window.DrumPages.ScrapPage,
    LoadPage: window.DrumPages.LoadPage,
  },
  data: function () {
    return {
      page: sessionStorage.getItem("drumcan_token") ? "feed" : "login",
      token: sessionStorage.getItem("drumcan_token") || "",
      display: sessionStorage.getItem("drumcan_name") || "",
      stations: [
        { id: "feed", label: "帧投喂" },
        { id: "preview", label: "解码预览" },
        { id: "folio", label: "正式录包册" },
        { id: "scrap", label: "废帧匣" },
        { id: "load", label: "总线负载" },
      ],
    };
  },
  created: function () {
    const self = this;
    window.DrumNav = {
      go: function (page) {
        self.page = page;
      },
    };
    if (this.token) this.refreshMe();
  },
  methods: {
    enter(payload) {
      this.token = payload.token;
      this.display = payload.display_name;
      sessionStorage.setItem("drumcan_token", payload.token);
      sessionStorage.setItem("drumcan_name", payload.display_name);
      this.page = "feed";
    },
    async refreshMe() {
      const result = await window.DrumApi("/api/session/me", {}, this.token);
      if (result.status !== 200) {
        this.logout(false);
        return;
      }
      this.display = result.data.display_name;
    },
    async logout(callApi) {
      if (callApi !== false && this.token) {
        await window.DrumApi("/api/session/logout", { method: "POST" }, this.token);
      }
      this.token = "";
      this.display = "";
      sessionStorage.removeItem("drumcan_token");
      sessionStorage.removeItem("drumcan_name");
      this.page = "login";
    },
  },
  template: `
    <div v-if="page === 'login'">
      <login-page @enter="enter"></login-page>
    </div>
    <div v-else class="console">
      <header class="spine">
        <div class="drum" aria-hidden="true"></div>
        <div class="brand">
          <h1>鼓罐录包</h1>
          <p>车队 CAN FD · 驱动桥与座舱</p>
        </div>
        <span class="who">{{ display }}</span>
        <button class="ghost" type="button" @click="logout">退出</button>
      </header>
      <nav class="bus">
        <button
          v-for="station in stations"
          :key="station.id"
          class="station"
          :class="{ on: page === station.id }"
          type="button"
          @click="page = station.id"
        >{{ station.label }}</button>
      </nav>
      <main class="stage">
        <feed-page v-show="page === 'feed'" :token="token" :active="page === 'feed'"></feed-page>
        <preview-page v-show="page === 'preview'" :token="token" :active="page === 'preview'"></preview-page>
        <folio-page v-show="page === 'folio'" :token="token" :active="page === 'folio'"></folio-page>
        <scrap-page v-show="page === 'scrap'" :token="token" :active="page === 'scrap'"></scrap-page>
        <load-page v-show="page === 'load'" :token="token" :active="page === 'load'"></load-page>
      </main>
    </div>
  `,
}).mount("#app");
