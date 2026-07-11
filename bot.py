import os
import discord
from discord.ext import commands
from config import TOKEN, DATABASE, CV_DIR
from logic import DB_Manager, get_career_advice

os.makedirs(CV_DIR, exist_ok=True)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
manager = DB_Manager(DATABASE)


# ─── helpers ────────────────────────────────────────────────────────────────

def make_check(ctx):
    def check(msg):
        return msg.author == ctx.author and msg.channel == ctx.channel
    return check


async def ask(ctx, prompt, check, *, delete_after=None):
    await ctx.send(prompt, delete_after=delete_after)
    msg = await bot.wait_for("message", check=check)
    return msg.content.strip()


# ─── views & buttons ──────────────────────────────────────────��─────────────

class LamarSekarangButton(discord.ui.Button):
    def __init__(self, job_id):
        super().__init__(
            label="Lamar sekarang",
            style=discord.ButtonStyle.success,
        )
        self.job_id = job_id

    async def callback(self, interaction: discord.Interaction):
        user_id = interaction.user.id
        bio = manager.get_biodata(user_id)

        if not bio:
            await interaction.response.send_message(
                "⚠️ Kamu belum mengisi biodata.\n"
                "Silakan jalankan `!biodata` terlebih dahulu, lalu coba lagi.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            f"📄 Hai **{bio[1]}**, silakan upload CV kamu dalam format **PDF**.\n"
            f"Saya tunggu di chat ini ya (maks 2 menit)."
        )

        def check(msg):
            return (
                msg.author.id == user_id
                and msg.channel.id == interaction.channel_id
                and len(msg.attachments) == 1
            )

        try:
            msg = await bot.wait_for("message", check=check, timeout=120)
        except Exception:
            await interaction.channel.send("⌛ Waktu upload CV habis. Silakan klik tombol Lamar lagi.")
            return

        attachment = msg.attachments[0]
        if not attachment.filename.lower().endswith(".pdf"):
            await interaction.channel.send(
                f"⚠️ File `{attachment.filename}` bukan PDF.\n"
                "Mohon upload CV dalam format PDF."
            )
            return

        cv_filename = f"{user_id}_{self.job_id}_{attachment.filename}"
        cv_path = os.path.join(CV_DIR, cv_filename)
        await attachment.save(cv_path)
        manager.record_lamaran(user_id, self.job_id, cv_filename)

        await interaction.channel.send(
            f"✅ **Lamaran Anda sudah dikirim.**\n"
            f"📎 CV `{attachment.filename}` telah diterima untuk posisi ini.\n"
            f"Terima kasih, **{bio[1]}**! Semoga sukses 🙏"
        )
        self.disabled = True
        self.view.stop()


class ApplyView(discord.ui.View):
    def __init__(self, job_id):
        super().__init__(timeout=180)

        print("✅ ApplyView dibuat")

        self.add_item(LamarSekarangButton(job_id))

        print("✅ Button berhasil ditambahkan")


class LihatDetailButton(discord.ui.Button):
    def __init__(self, job_row):
        super().__init__(
            label=f"Lihat detail ({job_row[1][:20]})",
            style=discord.ButtonStyle.primary,
        )
        self.job_id = job_row[0]

    async def callback(self, interaction: discord.Interaction):
        job = manager.get_job(self.job_id)
        if not job:
            await interaction.response.send_message(
                "❌ Lowongan tidak ditemukan.", ephemeral=True
            )
            return

        _, position, company, description, requirements, salary, major_req = job
        detail = (
            f"💼 **{position}**\n"
            f"🏢 Perusahaan: **{company}**\n"
            f"💰 Gaji: {salary}\n"
            f"🎓 Jurusan: {major_req}\n\n"
            f"📝 **Deskripsi:**\n{description}\n\n"
            f"📌 **Requirements:**\n{requirements}"
        )
        await interaction.response.send_message(
            detail, view=ApplyView(self.job_id)
        )


class JobListView(discord.ui.View):
    def __init__(self, jobs):
        super().__init__(timeout=180)
        for job in jobs:
            self.add_item(LihatDetailButton(job))


# ─── events ─────────────────────────────────────────────────────────────────

@bot.event
async def on_ready():
    manager.create_tables()
    print(f"Bot siap. Login sebagai {bot.user}")


# ─── commands ───────────────────────────────────────────────────────────────

@bot.command(name="start")
async def help_command(ctx):
    await ctx.send(
        "**📋 Daftar Perintah Bot Career**\n\n"
        "`!biodata` — input / perbarui data dirimu (nama, umur, jurusan, minat, gaji)\n"
        "`!profil` — melihat biodata yang sudah disimpan\n"
        "`!loker` — lihat lowongan kerja terbaru (maks 10)\n"
        "`!jumlah_loker` — melihat jumlah seluruh lowongan kerja\n"
        "`!lokerjurusan` — lihat lowongan yang sesuai jurusamu\n"
        "`!karir` — saran karir berdasarkan jurusamu\n"
        "`!tentang` — informasi mengenai CareerBot\n\n"
        "💡 Tips: jalankan `!biodata` dulu sebelum menggunakan fitur lainnya."
    )

@bot.command(name="tentang")
async def tentang(ctx):
    await ctx.send(
        "**🤖 CareerBot v1.0**\n\n"
        "CareerBot merupakan bot Discord yang membantu pengguna "
        "mencari lowongan kerja dan rekomendasi karier sesuai jurusan.\n\n"
        "👩‍💻 Developer: Nadiah Cahyadewi Ihsani"
    )

@bot.command(name="biodata")
async def biodata(ctx):
    check = make_check(ctx)
    existing = manager.get_biodata(ctx.author.id)

    if existing:
        await ctx.send(
            f"📄 Data kamu saat ini:\n"
            f"• Nama: {existing[1]}\n"
            f"• Umur: {existing[2]}\n"
            f"• Jurusan: {existing[3]}\n"
            f"• Minat: {existing[4] or '-'}\n"
            f"• Ekspektasi gaji: {existing[5] or '-'}\n\n"
            "Ketik apa saja untuk memperbarui, atau `batal` untuk membatalkan."
        )
        reply = await bot.wait_for("message", check=check)
        if reply.content.strip().lower() == "batal":
            await ctx.send("❌ Dibatalkan.")
            return

    name = await ask(ctx, "📝 Masukkan **nama lengkap** kamu:", check)

    while True:
        age_str = await ask(ctx, "🎂 Masukkan **umur** kamu (angka):", check)
        try:
            age = int(age_str)
            if age <= 0:
                raise ValueError
            break
        except ValueError:
            await ctx.send("⚠️ Umur harus angka positif. Coba lagi.")

    major = await ask(ctx, "🎓 Masukkan **jurusan / sekolah** kamu:", check)
    interest = await ask(ctx, "💡 Masukkan **minat** kamu (mis. AI, desain, finance):", check)
    expected_salary = await ask(ctx, "💰 Masukkan **ekspektasi gaji** (mis. Rp 8.000.000):", check)

    manager.upsert_biodata(ctx.author.id, name, age, major, interest, expected_salary)
    await ctx.send(
        f"✅ **Biodata berhasil disimpan!**\n\n"
        f"👤 Nama: {name}\n"
        f"🎂 Umur: {age}\n"
        f"🎓 Jurusan: {major}\n"
        f"💡 Minat: {interest}\n"
        f"💰 Ekspektasi gaji: {expected_salary}"
    )

@bot.command(name="profil")
async def profil(ctx):
    bio = manager.get_biodata(ctx.author.id)

    if not bio:
        await ctx.send(
            "⚠️ Kamu belum memiliki biodata.\n"
            "Silakan gunakan `!biodata` terlebih dahulu."
        )
        return

    _, nama, umur, jurusan, minat, gaji = bio

    await ctx.send(
        f"## 👤 Profil Pengguna\n\n"
        f"**Nama:** {nama}\n"
        f"**Umur:** {umur}\n"
        f"**Jurusan:** {jurusan}\n"
        f"**Minat:** {minat}\n"
        f"**Ekspektasi Gaji:** {gaji}"
    )

@bot.command(name="loker")
async def loker(ctx):
    jobs = manager.list_jobs(limit=10)
    if not jobs:
        await ctx.send("📭 Belum ada lowongan kerja tersedia.")
        return

    total = manager.count_jobs()
    shown = len(jobs)

    lines = [f"**{i+1}. {job[1]}** — {job[2]}" for i, job in enumerate(jobs)]
    await ctx.send(
        f"**💼 Daftar Lowongan Kerja** (menampilkan {shown} dari {total})\n\n"
        + "\n".join(lines)
        + "\n\nKlik tombol **Lihat detail** di bawah untuk info lengkap dan melamar:"
        ,
        view=JobListView(jobs),
    )

@bot.command(name="jumlah_loker")
async def jumlah_loker(ctx):
    total = manager.count_jobs()

    await ctx.send(
        f"📊 Saat ini tersedia **{total}** lowongan kerja di database."
    )

@bot.command(name="lokerjurusan")
async def lokerjurusan(ctx):
    bio = manager.get_biodata(ctx.author.id)
    if not bio:
        await ctx.send(
            "⚠️ Kamu belum mengisi biodata.\n"
            "Jalankan `!biodata` dulu ya, baru coba `!lokerjurusan` lagi."
        )
        return

    major = bio[3]
    jobs = manager.list_jobs_by_major(major, limit=10)
    if not jobs:
        await ctx.send(
            f"📭 Belum ada lowongan yang sesuai dengan jurusan **{major}**.\n"
            "Coba cek `!loker` untuk semua lowongan."
        )
        return

    lines = [f"**{i+1}. {job[1]}** — {job[2]}" for i, job in enumerate(jobs)]
    await ctx.send(
        f"**🎓 Lowongan untuk Jurusan: {major}**\n\n"
        + "\n".join(lines)
        + "\n\nKlik tombol **Lihat detail** di bawah untuk info lengkap dan melamar:",
        view=JobListView(jobs),
    )


@bot.command(name="karir")
async def karir(ctx):
    bio = manager.get_biodata(ctx.author.id)
    if not bio:
        await ctx.send(
            "⚠️ Kamu belum mengisi biodata.\n"
            "Jalankan `!biodata` dulu ya, baru coba `!karir` lagi."
        )
        return

    _, name, age, major, interest, expected_salary = bio
    roles = get_career_advice(major)

    role_lines = "\n".join(f"• {r}" for r in roles)
    await ctx.send(
        f"🎯 **Saran Karir untuk {name}**\n\n"
        f"🎓 Jurusan: **{major}**\n"
        f"💡 Minat: {interest or '-'}\n"
        f"💰 Ekspektasi gaji: {expected_salary or '-'}\n\n"
        f"**Jalur karir yang cocok:**\n{role_lines}\n\n"
        f"📌 **Tips:** bangun portofolio di bidang *{major.lower()}* lewat "
        f"proyek nyata, sertifikasi, dan magang. Networking lewat komunitas "
        f"profesional juga sangat membantu! 🚀"
    )


# ─── run ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    bot.run(TOKEN)