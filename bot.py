import discord, json, os
from discord import ui
cfg={"token":os.environ["DISCORD_TOKEN"],"auth_channel_id":os.environ["AUTH_CHANNEL_ID"],"role_name":"認証済み"}
def load(f,d):
    try: return json.load(open(f,encoding="utf-8"))
    except: return d
class AuthModal(ui.Modal,title="認証"):
    tid=ui.TextInput(label="Twitter ID")
    word=ui.TextInput(label="認証ワード")
    async def on_submit(self,interaction):
        codes=load("codes.json",{}); used=load("used.json",{})
        tid=self.tid.value.strip().lstrip("@"); word=self.word.value.strip()
        if codes.get(tid)!=word:
            await interaction.response.send_message("認証ワードが合ってないよ",ephemeral=True); return
        if tid in used and used[tid]!=interaction.user.id:
            await interaction.response.send_message("このワードは使用済みだよ",ephemeral=True); return
        used[tid]=interaction.user.id; json.dump(used,open("used.json","w",encoding="utf-8"))
        role=discord.utils.get(interaction.guild.roles,name=cfg.get("role_name","認証済み"))
        if role: await interaction.user.add_roles(role)
        await interaction.response.send_message("認証OK！イラストが見れるようになったよ",ephemeral=True)
class AuthView(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="認証する",style=discord.ButtonStyle.primary,custom_id="auth_btn")
    async def btn(self,interaction,button):
        await interaction.response.send_modal(AuthModal())
intents=discord.Intents.default(); intents.members=True
client=discord.Client(intents=intents)
@client.event
async def on_ready():
    client.add_view(AuthView())
    ch=client.get_channel(int(cfg["auth_channel_id"]))
    if ch: await ch.send("下のボタンから認証してね（入力内容は他の人に見えません）",view=AuthView())
    print("ready")
client.run(cfg["token"])
