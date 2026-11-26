const STORAGE_KEY = "laporan-produksi-harian";
const $ = (id) => document.getElementById(id);
let reports = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
let selectedId = null;

const today = new Date();
$("today").textContent = new Intl.DateTimeFormat("id-ID", { day: "2-digit", month: "long", year: "numeric" }).format(today);
$("tanggal").value = today.toISOString().slice(0, 10);

function num(value) {
  return Number(value) || 0;
}

function format(value) {
  return new Intl.NumberFormat("id-ID", { maximumFractionDigits: 2 }).format(value);
}

function updatePreview() {
  const target = num($("target").value);
  const hasil = num($("hasil").value);
  const percent = target ? hasil / target * 100 : 0;
  $("preview").textContent = `${percent.toFixed(1)}%`;
  $("preview-detail").textContent = target ? (percent >= 100 ? "Target tercapai atau terlampaui" : percent >= 80 ? "Mendekati target produksi" : "Masih di bawah target") : "Isi target dan hasil produksi";
}

function refresh() {
  const totalTarget = reports.reduce((sum, r) => sum + r.target, 0);
  const totalHasil = reports.reduce((sum, r) => sum + r.hasil, 0);
  const totalReject = reports.reduce((sum, r) => sum + r.reject, 0);
  const totalHours = reports.reduce((sum, r) => sum + r.jam, 0);
  const achievement = totalTarget ? totalHasil / totalTarget * 100 : 0;
  const rejectRate = totalHasil ? totalReject / totalHasil * 100 : 0;

  const cards = [
    ["Total Laporan", reports.length, "laporan tersimpan", "#2563eb"],
    ["Total Target", format(totalTarget), "unit produksi", "#0e7490"],
    ["Total Hasil", format(totalHasil), "unit produksi", "#0f9d75"],
    ["Pencapaian", `${achievement.toFixed(1)}%`, "rata-rata target", "#d97706"],
    ["Total Reject", format(totalReject), "unit reject", "#c2414d"]
  ];
  $("cards").innerHTML = cards.map(([title, value, caption, accent]) =>
    `<article class="card" style="--accent:${accent}"><span>${title}</span><strong>${value}</strong><small>${caption}</small></article>`
  ).join("");
  $("good").textContent = `${format(totalHasil - totalReject)} unit`;
  $("reject-rate").textContent = `${rejectRate.toFixed(1)}%`;
  $("hours").textContent = `${format(totalHours)} jam`;
  $("performance").innerHTML = !reports.length
    ? "Belum ada data produksi.<br>Tambahkan laporan pertama melalui formulir di sebelah kiri."
    : achievement >= 100 ? `Performa sangat baik. Rata-rata pencapaian berada di ${achievement.toFixed(1)}% dari total target.`
    : achievement >= 80 ? `Performa cukup baik. Rata-rata pencapaian berada di ${achievement.toFixed(1)}% dan masih dapat ditingkatkan.`
    : `Perlu perhatian. Rata-rata pencapaian baru ${achievement.toFixed(1)}% dari total target.`;

  $("table-body").innerHTML = reports.map((r) => {
    const percent = r.target ? r.hasil / r.target * 100 : 0;
    return `<tr data-id="${r.id}" class="${r.id === selectedId ? "selected" : ""}"><td>${r.id}</td><td>${r.tanggal}</td><td>${r.operator}</td><td>${r.mesin}</td><td>${format(r.target)}</td><td>${format(r.hasil)}</td><td>${format(r.reject)}</td><td>${format(r.jam)}</td><td>${percent.toFixed(1)}%</td></tr>`;
  }).join("");
  localStorage.setItem(STORAGE_KEY, JSON.stringify(reports));
}

$("report-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const tanggal = $("tanggal").value;
  const target = num($("target").value);
  const hasil = num($("hasil").value);
  const reject = num($("reject").value);
  const jam = num($("jam").value);
  const operator = $("operator").value.trim();
  const mesin = $("mesin").value.trim();

  if (!tanggal || target <= 0 || !hasil && hasil !== 0 || !jam && jam !== 0 || !operator || !mesin) {
    $("status").textContent = "Lengkapi tanggal, target, hasil, jam, operator, dan mesin.";
    return;
  }
  if (reject > hasil) {
    $("status").textContent = "Produk reject tidak boleh lebih besar dari hasil produksi.";
    return;
  }

  if (selectedId) {
    const report = reports.find((item) => item.id === selectedId);
    Object.assign(report, { tanggal, target, hasil, reject, jam, operator, mesin });
    $("status").textContent = `Laporan ID ${selectedId} berhasil diperbarui`;
  } else {
    const id = reports.reduce((max, item) => Math.max(max, item.id), 0) + 1;
    reports.unshift({ id, tanggal, target, hasil, reject, jam, operator, mesin });
    $("status").textContent = "Laporan berhasil disimpan";
  }
  selectedId = null;
  $("save-button").textContent = "Simpan Laporan";
  event.target.reset();
  $("tanggal").value = today.toISOString().slice(0, 10);
  $("reject").value = "0";
  updatePreview();
  refresh();
});

["target", "hasil"].forEach((id) => $(id).addEventListener("input", updatePreview));

$("table-body").addEventListener("click", (event) => {
  const row = event.target.closest("tr");
  if (!row) return;
  selectedId = Number(row.dataset.id);
  const report = reports.find((item) => item.id === selectedId);
  $("tanggal").value = report.tanggal;
  $("operator").value = report.operator;
  $("mesin").value = report.mesin;
  $("target").value = report.target;
  $("hasil").value = report.hasil;
  $("reject").value = report.reject;
  $("jam").value = report.jam;
  $("save-button").textContent = "Perbarui Laporan";
  $("status").textContent = `Laporan ID ${selectedId} sedang diedit`;
  updatePreview();
  refresh();
});

$("delete").addEventListener("click", () => {
  if (!selectedId) {
    $("status").textContent = "Pilih salah satu laporan pada tabel terlebih dahulu.";
    return;
  }
  if (!confirm("Yakin ingin menghapus laporan yang dipilih?")) return;
  reports = reports.filter((item) => item.id !== selectedId);
  selectedId = null;
  $("status").textContent = "Laporan berhasil dihapus";
  $("report-form").reset();
  $("tanggal").value = today.toISOString().slice(0, 10);
  $("reject").value = "0";
  $("save-button").textContent = "Simpan Laporan";
  updatePreview();
  refresh();
});

$("export").addEventListener("click", () => {
  if (!reports.length) {
    $("status").textContent = "Belum ada laporan yang dapat diekspor.";
    return;
  }
  const header = ["ID", "Tanggal", "Target Produksi", "Hasil Produksi", "Produk Reject", "Operator", "Mesin", "Jam Produksi", "Pencapaian Target (%)"];
  const rows = reports.map((r) => [r.id, r.tanggal, r.target, r.hasil, r.reject, r.operator, r.mesin, r.jam, r.target ? (r.hasil / r.target * 100).toFixed(1) : "0"]);
  const csv = [header, ...rows].map((row) => row.map((value) => `"${String(value).replaceAll('"', '""')}"`).join(";")).join("\n");
  const url = URL.createObjectURL(new Blob(["\ufeff" + csv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `laporan-produksi-${today.toISOString().slice(0, 10)}.csv`;
  link.click();
  URL.revokeObjectURL(url);
  $("status").textContent = "Data berhasil diekspor ke file CSV.";
});

$("report-form").addEventListener("reset", () => {
  selectedId = null;
  $("save-button").textContent = "Simpan Laporan";
  setTimeout(updatePreview, 0);
});

refresh();
