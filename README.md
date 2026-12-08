# Amplified Agents website (preview)

Static preview of the Amplified Agents website, served at https://amplifiedagents.ai. www.amplifiedagents.ai redirects to that apex host.

Search engines are asked not to index it (`robots.txt` still has `Disallow: /`, and every page still has a `noindex, nofollow` meta tag). `robots.txt` also points at `sitemap.xml` so the map is ready when indexing is turned on. `netlify.toml` publishes this folder with no build step for the move off GitHub Pages. `CNAME` stays so the current host keeps working until DNS moves.
