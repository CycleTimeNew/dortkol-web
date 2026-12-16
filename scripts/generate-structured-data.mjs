/**
 * Generates page-specific JSON-LD for every localized Dortkol Apps homepage.
 * Uses only facts already present in the visible HTML and the app links in the site.
 * No synthetic reviews, ratings, download counts, prices, or company details.
 */
import fs from "node:fs";
import path from "node:path";

const root = process.cwd();
const apps = [
  { id: "foodscore", name: "FoodScore AI", url: "https://foodscore.dortkol.app/", store: "https://apps.apple.com/app/id6777368862", image: "https://dortkol.app/assets/apps/foodscore/icon.png", category: "HealthApplication" },
  { id: "lora", name: "Lora AI", url: "https://lora.dortkol.app/", store: "https://apps.apple.com/app/id6809703262", image: "https://dortkol.app/assets/apps/lora/icon.png", category: "MultimediaApplication" },
  { id: "vakit", name: "Vakit", url: "https://vakit.dortkol.app/", store: "https://apps.apple.com/app/id6792342281", image: "https://dortkol.app/assets/apps/vakit/icon.png", category: "LifestyleApplication" },
  { id: "firsatbul", name: "Fırsat Bul", url: "https://firsatbul.dortkol.app/", store: "https://apps.apple.com/app/id6799500807", image: "https://dortkol.app/assets/apps/firsatbul/icon.png", category: "HomeApplication" },
];

const marker = 'data-dortkol-structured-data="true"';

function decodeHtml(value = "") {
  return value.replace(/&amp;/g, "&").replace(/&quot;/g, '"')
    .replace(/&#0*39;|&#x0*27;/gi, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">");
}
function plainText(value = "") {
  return decodeHtml(value.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim());
}
function getMeta(html, key, attribute = "name") {
  const tags = html.match(/<meta\b[^>]*>/gi) ?? [];
  for (const tag of tags) {
    const attr = tag.match(new RegExp(attribute + "=[\"']([^\"']+)[\"']", "i"))?.[1];
    const content = tag.match(/content=["']([^"']*)["']/i)?.[1];
    if (attr === key && content !== undefined) return decodeHtml(content);
  }
  return "";
}
function getCanonical(html, fallback) {
  const tags = html.match(/<link\b[^>]*>/gi) ?? [];
  for (const tag of tags) {
    if (/rel=["']canonical["']/i.test(tag)) {
      return tag.match(/href=["']([^"']+)["']/i)?.[1] ?? fallback;
    }
  }
  return fallback;
}
function getAppDescription(html, id) {
  const start = html.indexOf('id="' + id + '"');
  if (start < 0) return "";
  const fragment = html.slice(start, start + 5000);
  const lead = fragment.match(/<p\s+class=["']chapter-lead["'][^>]*>([\s\S]*?)<\/p>/i)?.[1];
  return plainText(lead ?? "");
}
function pageFiles() {
  const files = [path.join(root, "index.html")];
  for (const entry of fs.readdirSync(root, { withFileTypes: true })) {
    if (!entry.isDirectory() || entry.name.startsWith(".")) continue;
    const candidate = path.join(root, entry.name, "index.html");
    if (fs.existsSync(candidate)) files.push(candidate);
  }
  return files;
}

let updated = 0;
for (const file of pageFiles()) {
  let html = fs.readFileSync(file, "utf8");
  const lang = html.match(/<html[^>]*\blang=["']([^"']+)["']/i)?.[1] ?? "en";
  const fallback = file === path.join(root, "index.html")
    ? "https://dortkol.app/"
    : "https://dortkol.app/" + path.basename(path.dirname(file)) + "/";
  const canonical = getCanonical(html, fallback);
  const title = getMeta(html, "og:title", "property") || html.match(/<title>([\s\S]*?)<\/title>/i)?.[1] || "Dörtkol Apps";
  const description = getMeta(html, "description") || getMeta(html, "og:description", "property");

  const graph = [
    { "@type": "Organization", "@id": "https://dortkol.app/#organization", name: "Dörtkol Apps", alternateName: "Dortkol Apps", url: "https://dortkol.app/" },
    { "@type": "WebSite", "@id": "https://dortkol.app/#website", name: "Dörtkol Apps", url: "https://dortkol.app/", publisher: { "@id": "https://dortkol.app/#organization" }, inLanguage: lang },
    { "@type": "WebPage", "@id": canonical + "#webpage", url: canonical, name: plainText(title), description: plainText(description), inLanguage: lang, isPartOf: { "@id": "https://dortkol.app/#website" }, about: { "@id": "https://dortkol.app/#organization" }, mainEntity: { "@id": canonical + "#app-list" } },
    { "@type": "ItemList", "@id": canonical + "#app-list", name: lang === "tr" ? "Dörtkol Apps uygulamaları" : "Dörtkol Apps applications", itemListOrder: "https://schema.org/ItemListOrderAscending", numberOfItems: apps.length, itemListElement: apps.map((app, index) => ({ "@type": "ListItem", position: index + 1, item: { "@id": "https://dortkol.app/#app-" + app.id } })) },
    ...apps.map((app) => ({ "@type": "SoftwareApplication", "@id": "https://dortkol.app/#app-" + app.id, name: app.name, description: getAppDescription(html, app.id) || undefined, url: app.url, downloadUrl: app.store, sameAs: app.store, image: app.image, operatingSystem: "iOS", applicationCategory: app.category, inLanguage: lang }))
  ];

  const jsonLd = '<script type="application/ld+json" ' + marker + '>\n'
    + JSON.stringify({ "@context": "https://schema.org", "@graph": graph }, null, 2)
    + '\n</script>';
  const existing = new RegExp('<script\\b(?=[^>]*' + marker + ')[^>]*>[\\s\\S]*?<\\/script>', "i");
  if (existing.test(html)) {
    html = html.replace(existing, jsonLd);
  } else {
    if (!/<\/head>/i.test(html)) throw new Error("Missing </head> in " + file);
    html = html.replace(/<\/head>/i, jsonLd + "\n</head>");
  }
  fs.writeFileSync(file, html);
  updated += 1;
}
console.log("Generated JSON-LD for " + updated + " localized homepage(s).");
