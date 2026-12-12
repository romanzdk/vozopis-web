# Vozopis – promo web

Prezentační web služby **Vozopis – elektronická servisní kniha**. Statický web bez build kroku, hostovaná na GitHub Pages na doméně <https://vozopis.cz> (soubor `CNAME`). DNS u Forpsi: A záznamy domény na 185.199.108.153, .109.153, .110.153, .111.153 a `www` jako CNAME na `romanzdk.github.io`. Stará doména eservisnikniha.cz přesměrovává na vozopis.cz přes repozitář `romanzdk/eservisnikniha-redirect`.

- `index.html` – úvodní stránka
- `pro-servisy.html`, `pro-majitele.html`, `pro-kupujici.html` – stránky pro jednotlivé skupiny návštěvníků
- `podminky.html` a `ochrana-udaju.html` – právní stránky
- `404.html` – stránka pro neexistující adresy (GitHub Pages ji použije sám)
- `assets/style.css` – vzhled
- `assets/fonts/` – Barlow a Barlow Condensed (stejné jako v aplikaci) hostované lokálně, takže se nic nenačítá od Googlu a web nepotřebuje cookie lištu; licence SIL OFL 1.1 je v `assets/fonts/OFL.txt`
- `assets/og.png` – náhled pro sdílení na sociálních sítích
- `assets/favicon.svg` a `apple-touch-icon.png` – ikony
- `.github/workflows/uptime.yml` – kontrola dostupnosti každých 10 minut (vozopis.cz, `/healthz` ostré aplikace a dema)
- `.github/workflows/check-links.yml` – offline kontrola interních odkazů a kotev v HTML při PR (`python3 .github/scripts/check_links.py`)
- Návštěvnost měří GoatCounter (skript z `gc.zgo.at` se SRI hashem, bez cookies) a každá stránka má CSP v `<meta>`. Při změně verze skriptu přepočítejte SRI hash ve všech stránkách.
- `robots.txt` a `sitemap.xml` – pro vyhledávače. Když přidáte novou stránku, doplňte ji do mapy a upravte `lastmod`

## Vývoj a nasazení

Web nemá build krok, závislosti ani testy – nasazuje se jako statické soubory.

- Náhled lokálně: `python3 -m http.server 8000` v kořeni repozitáře a otevřít <http://localhost:8000>, nebo rovnou otevřít `index.html` v prohlížeči.
- Kontrola před commitem: projít změněné stránky v prohlížeči (desktop i mobil), ověřit odkazy a konzoli.
- Nasazení: push do `main`. GitHub Pages publikuje obsah větve automaticky (soubor `.nojekyll` vypíná Jekyll, `CNAME` drží doménu).

## Licence

Všechna práva vyhrazena, žádné další použití bez písemného souhlasu. Podrobnosti v [LICENSE](LICENSE). Repozitář je veřejný jen kvůli GitHub Pages.

## Seznam servisů

Sekce „Najít servis“ načítá živý seznam z ostré aplikace: `https://muj.vozopis.cz/autoservisy.json` (konstanta `DIR_URL` v `index.html`). Dokud je seznam prázdný, sekce i odkazy na ni jsou skryté. Objeví se samy s prvním servisem, který souhlasí se zveřejněním.

## Podmínky a ochrana údajů

`podminky.html` je vygenerovaná kopie návrhů z repa aplikace (`docs/pravni/*.md`, bez poznámek pro advokáta). Po změně podmínek ji vygenerujte znovu stejným postupem (Markdown → HTML) a commitněte. `ochrana-udaju.html` se píše ručně a má odpovídat stránce Ochrana osobních údajů v aplikaci.

## Kontaktní formulář

Formulář v sekci Kontakt odesílá zprávy do ostré aplikace (`https://muj.vozopis.cz/api/kontakt/`, atribut `data-endpoint`). Zprávy jsou v administraci aplikace, provozovatel dostane e-mail s odkazem (bez obsahu zprávy). Když odeslání selže, formulář nabídne e-mail.

