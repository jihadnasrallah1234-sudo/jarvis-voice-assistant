module.exports = {
  version: "3.0",
  title: "Jarvis Voice Assistant",
  description: "Assistant vocal local avec mot de reveil 'Jarvis', popup plein ecran, cerveau Claude.",
  icon: "icon.png",
  menu: async (kernel) => {
    let installed = await kernel.exists(__dirname, "env")
    if (installed) {
      return [
        {
          default: true,
          icon: "fa-solid fa-microphone",
          text: "Lancer Jarvis",
          href: "start.js"
        },
        {
          icon: "fa-solid fa-arrows-rotate",
          text: "Reinstaller",
          href: "install.js"
        }
      ]
    } else {
      return [
        {
          default: true,
          icon: "fa-solid fa-download",
          text: "Installer",
          href: "install.js"
        }
      ]
    }
  }
}
