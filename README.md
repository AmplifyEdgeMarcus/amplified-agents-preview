# Amplified Agents website (preview)

Static preview of the Amplified Agents website, served at https://amplifiedagents.ai. www.amplifiedagents.ai redirects to that apex host.

Search engines may index the public pages. `robots.txt` allows crawling and points at `sitemap.xml`. The Snapshot Report confirmation page (`/thank-you`) stays `noindex` and is left out of the XML sitemap. `netlify.toml` publishes this folder with no build step. `CNAME` stays so the current host keeps working until DNS moves.

## Blog posts

Posts are static HTML in `blog/`. The index is `blog/index.html` (`/blog`). Each article is `blog/<slug>.html`, served at `/blog/<slug>`.

To add a post, duplicate an existing article, update the title, description, canonical URL, dates, H1, and the BlogPosting and FAQPage JSON-LD (author and publisher stay "Amplified Agents"), then add a card at the top of `blog/index.html`, the URL in `sitemap.xml` and `sitemap.html`, and a clean-URL redirect in `netlify.toml`. There is a longer comment at the top of `blog/index.html`.

## Product pages

Individual product pages live in `products/`, except Citation Builder, which is `citation-builder.html` at `/citation-builder`. They are not in the main menu. Each one is linked from its card in the Individual products section on `packages.html`, listed in `sitemap.xml` and `sitemap.html`, and given a clean-URL redirect in `netlify.toml`.

