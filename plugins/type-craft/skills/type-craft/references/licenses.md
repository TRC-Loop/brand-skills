# Font licenses, explained simply

A font is software. You do not buy it, you get a license that says what you may do with it. This is a plain-language overview, not legal advice. The license text that comes with the font is what counts.

## Contents

1. The questions a license answers
2. Open-source licenses
3. Free but not open
4. Commercial licenses
5. Subscriptions and hosted fonts
6. System fonts
7. Quick answers
8. Checking a font file
9. Licensing a font you made

## 1. The questions a license answers

Read any font license looking for these six things:

1. **Commercial use:** may I use it for work that makes money?
2. **Where:** on my computer (desktop), on a website (web), inside an app or game (app), in e-books, on a server that generates documents?
3. **How much:** how many users, page views, apps or domains?
4. **Self-hosting:** may I put the font file on my own server?
5. **Changing it:** may I convert, subset or modify the file?
6. **Passing it on:** may I give the file to a client, a contractor, or ship it in open-source code?

## 2. Open-source licenses

Free to use for anything, including commercial work, on any number of sites and devices. You may self-host, embed, convert and subset.

| License | In short | Conditions |
|---|---|---|
| **SIL Open Font License (OFL) 1.1** | the standard for open fonts; nearly all of Google Fonts | keep the license with the font files; do not sell the font files on their own; modified versions stay under the OFL; if the font declares a Reserved Font Name, a modified version must use a different name |
| **Apache License 2.0** | a few older fonts (earlier versions of Roboto and Open Sans) | keep the license and notices; modified versions may be relicensed |
| **Ubuntu Font License** | the Ubuntu family | like the OFL, with naming rules for modified versions |
| **Public domain, CC0** | rare | none |

Think of the OFL as "MIT for fonts, with two extras": the font may not be sold by itself, and changed versions stay open.

What the OFL does **not** require:

- No credit on your website or in your app. (Keep the license file where you redistribute the font files, for example in your repository's fonts folder.)
- It does not make your website, app or document open source. Only the font stays OFL.

The Reserved Font Name point: converting to WOFF2 or subsetting is technically a modification. If a font reserves its name, a strict reading says the modified file should be renamed. Most current open fonts reserve no name, and web use of subsets is universal practice. If it matters to you, check the font's OFL header for "Reserved Font Name".

## 3. Free but not open

"Free" on a download site can mean several things.

| Label | Meaning |
|---|---|
| **Free for personal use** | not for anything commercial: no client work, no company site, no product, no monetized channel. A commercial license must be bought |
| **Free for commercial use, custom license** | usable in commercial work, but usually no redistribution and no modification. Fontshare's fonts (Satoshi, General Sans, Clash Display, Cabinet Grotesk) are like this. You may use them; you may not put the files in an open-source repository |
| **Trial or test fonts** | for trying out in mockups only. Not for anything published |
| **Demo versions** | incomplete character set, personal use |
| **Donationware** | free, payment voluntary; read whether commercial use is included |
| **"Free" on an aggregator site** | often uploaded without the right to do so. Get fonts from the foundry, the designer or a known library |

If the license is missing or unclear, you have no license. Ask the foundry or choose another font.

## 4. Commercial licenses

Paid fonts are licensed per kind of use. One purchase rarely covers everything.

| License type | Covers | Usually measured by |
|---|---|---|
| **Desktop** | installing on computers; making print, images, PDFs, logos | number of users or computers |
| **Web** | `@font-face` on websites | monthly page views or visitors, sometimes number of domains |
| **App** | embedding in a mobile, desktop or game app | number of apps or titles, sometimes installs |
| **E-pub** | embedding in e-books | number of titles |
| **Server** | software where end users create documents with the font (web-to-print, design tools) | per server or per year; expensive |
| **Broadcast, digital ads** | film, TV, ad networks | per campaign or year |
| **Enterprise, unlimited** | everything for one organization | negotiated |

Typical terms:

- A desktop license normally lets you create static images and logos for commercial use. It does not include web or app embedding.
- Web licenses are often a one-time payment for a page view tier, sometimes an annual fee. Self-hosting is normally allowed and expected; some foundries require their hosted script instead.
- **Modification** (subsetting, converting, adding glyphs) may need permission. Many foundries allow subsetting for web use; check.
- **Clients:** the license belongs to whoever bought it. An agency's desktop license does not cover the client's website. The client needs their own web license.
- **Contractors** generally need their own license or coverage under the client's.
- **Logos:** allowed under most desktop licenses. A few foundries want an extra license for a logo used as a trademark.
- The license covers specific styles. Regular and bold are two purchases unless you buy the family.

Prices run from about 20 to 80 euros per style for small foundries up to thousands for large web tiers or enterprise use.

## 5. Subscriptions and hosted fonts

- **Adobe Fonts:** included with a Creative Cloud subscription. Web use only through Adobe's hosted embed code; self-hosting is not allowed. When the subscription ends, the fonts stop working. The hosted request has the same privacy question as any third-party CDN.
- **Monotype, Fontstand and similar:** rental or subscription models. Fonts stop being licensed when you stop paying.
- **Google Fonts:** a library of open-source fonts. The fonts are free to download and self-host. Using Google's CDN is a hosting choice with a privacy cost (see `web-fonts.md`), not a license requirement.

## 6. System fonts

Arial, Helvetica, Times New Roman, Segoe UI, San Francisco, Calibri and the like come with the operating system.

- You may **name** them in CSS. The visitor's own copy is used.
- You may **not** copy the files to your server or bundle them in an app. They are licensed to the user of that system only.
- Apple's San Francisco is licensed for designing and building software for Apple platforms. Use `system-ui` in CSS; do not ship the file.
- Using Helvetica in a logo needs a desktop license for Helvetica, which macOS users have through the system; Arial likewise on Windows.

## 7. Quick answers

| Question | Answer |
|---|---|
| Can I use a Google Font in a commercial product? | Yes |
| Do I have to credit an OFL font? | No. Keep the license file with the font files you redistribute |
| Can I put an OFL font in my open-source repository? | Yes, with its license file |
| Can I put a commercial font in a public repository? | No. That is redistribution |
| Can I subset or convert an OFL font? | Yes |
| Can I sell an OFL font? | Not by itself. Bundled inside a product (app, theme, device) is fine |
| Can I rename and tweak an OFL font? | Yes; the result stays OFL, and must be renamed if the original reserves its name |
| I bought a desktop license. Can I use it on my website? | Only as images. `@font-face` needs a web license |
| "Free for personal use" on my company's Instagram? | No, that is commercial |
| Can my client use the font I licensed? | Not on their site or computers. They need their own license |
| Is a font in a PDF a problem? | Embedding in PDFs is normally allowed by desktop licenses and by the font's embedding flag |
| Can I use a trial font in a pitch deck? | Usually only internally; not in anything delivered or published |
| The letter shapes are not copyrightable, so can I copy a font? | The font file is protected as software everywhere, and in Europe designs can be protected too. Do not rebuild or convert someone's font |
| Can I train on or trace a commercial font to make my own? | Tracing outlines is copying. Drawing your own letters from scratch is not |

## 8. Checking a font file

```bash
python3 scripts/fontinfo.py Font.woff2
```

The report shows:

- **license (in file)** and **license url:** what the font itself states in its name table. Open-source fonts say "SIL Open Font License" here. Empty or "All rights reserved" means look for a separate license.
- **embedding flag:** the font's own setting for embedding in documents (installable, editable, preview and print, or restricted). A restricted font must not be embedded.

The file's statement is a hint, not proof: files can be altered, and web or app rights are never recorded in the file. Keep the license text or receipt with the project.

## 9. Licensing a font you made

- **Open source:** use the OFL. Add the copyright line and license text as `OFL.txt` next to the font, and put the license into the font's name table (`"license"` in `font.json` for `buildfont.py`). Decide whether to reserve the font name. A general software license (MIT, GPL) is a poor fit for fonts: the GPL in particular raises the question of whether documents embedding the font are affected, which is why a "font exception" exists.
- **Commercial:** write or adapt an end-user license that answers the six questions in section 1, per license type.
- **Only for your own brand:** no license needed, but keep the sources and note who drew what, especially if contractors were involved.
- Your font must be your own work. If it started from an OFL font, it stays OFL and may need a new name.
