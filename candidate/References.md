# Design and asset register • BUSARA-WEB-G2-IMPLEMENTATION-003

13 December 2026 • Candidate review only. The approved direction is B. The comparison concerns two treatments of that direction. No external design example establishes a fact about Busara or a right to reproduce third-party materials.

## Reference study

The implementation team inspected the following public HTML, heading hierarchies and published interaction guidance during this review. This was a structural and editorial study. It did not include authenticated Mobbin screens, interviews, conversion data or a claim to have tested another site's UI. The links are for reviewers. None is a visitor-side asset dependency.

| Source and observation | Application and reason | Limit on reuse |
|---|---|---|
| [IBM Consulting](https://www.ibm.com/consulting) separates its delivery explanation from a navigable service taxonomy. | Give About and the Doctrine room to explain how decisions are made. Keep Solutions useful to a buyer with an immediate business requirement. | No IBM enterprise-scale, partner or implementation claims. The four Busara service lines and the six-stage method control the content. |
| [OVHcloud worldwide](https://www.ovhcloud.com/en/) groups options by tasks such as selecting infrastructure and managing an online presence. | Describe why a business might investigate each service before discussing dependencies. This lets visitors recognise a need without knowing a supplier SKU. | No borrowed catalogue, price, region, data-centre claim or promotional hierarchy. |
| [Cloudflare application services](https://www.cloudflare.com/application-services/) makes a distinction between a problem area, product-level explanations and further resources. | Give service and product entries explanatory text and named paths. Let a visitor distinguish an enquiry about services from an initiative in development. | No form, vendor imagery, customer story or capability claim was adopted. |
| [GOV.UK Design System, Accordion](https://design-system.service.gov.uk/components/accordion/) warns that hiding information may prevent discovery and advises trying clear headings first. | Keep essential service restrictions and long-form Doctrine passages visible without opening widgets. Nodes offer short orientation with a direct route to the document. | No GOV.UK styles, code or branding. |
| [Mobbin, Tooltip UI](https://mobbin.com/glossary/tooltip) distinguishes brief contextual help from essential information and describes both hover and tap. | Four concise explanations share one upright reading area. The trigger can be focused or touched. A full text route remains available without a pointing device. | No onboarding prompt, overlay screenshot or proprietary tooltip code. These are named controls paired with text, not an ARIA tooltip pattern. |
| [Mobbin, Table of Contents](https://mobbin.com/glossary/table-of-contents) describes section links for long or complex articles. | Separate document navigation from corporate navigation and distinguish the four concepts from the six stages. Readers can locate a section directly. | Hierarchy follows Busara's own material. No third-party editorial text or layout. |
| [Mobbin, Top Navigation Bar](https://mobbin.com/glossary/top-navigation-bar) and [Hyperlink](https://mobbin.com/glossary/hyperlink) discuss branding, actions and recognisable links. | Keep the conventional lockup, predictable menu and text labels for service paths. A link's purpose should be clear without interpreting an arrow. | Use native website links and a disclosure control. No app tab bar or borrowed icons. |
| [W3C, Understanding SC 1.4.13](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html) addresses dismissibility, persistence and moving the pointer onto revealed material. | Test Escape, keyboard focus, travel to the explanation, departure and intentional activation. Test reduced motion separately because information must stay available. | A review criterion only. Automated checks alone cannot establish AA conformance. |

Mobbin's older browsing route redirected to the generic discovery page. The public glossary pages above were individually accessible. No paid access or restricted material was used.

## Busara assets and derivations

The authoritative logo sources remain in the repository. Busara supplied these marks for this implementation. Owner authorisation covers project use and the dimensional illustration. Trademark registration, chain of title and broader redistribution permissions were not independently adjudicated. New illustration and code are project work for Busara. No separate public licence is asserted for them.

| Asset | Source, method and history | Use and accessibility |
|---|---|---|
| Standard emblem and lockup | Repository `assets/images/logo/busara-labs-mark.svg` and `busara-labs-mark-light.svg`. Corrected v2 artwork last changed in `cfece76160132c2c6b54e2cf1c83d53398c6b888`. No change to these originals. | The light SVG accompanies readable company text on dark backgrounds. A redundant image has empty alternative text. The home link receives its name from the wordmark. The original uses live type and permits serif fallback. Browser rendering of external SVG text can vary. |
| B1 and B2 dimensional emblem | `core.py` reads the pinned primary SVG. The source face uses the 200-unit coordinate system, polygon 30,40 → 170,40 → 135,160 → 65,160, and gold B at 100,93.3 with 100-unit size and central baseline. Projected side planes, gradients and trim extend the face for illustration. Rest pose, depth and emphasis vary. | A derivative for the homepage only. The decorative SVG plane is hidden from assistive technology. A separately named group, four controls and explanatory text convey the meaning. No replacement of either logo file. |
| Contour geometry and node field | Owner-provided motion-reactive keystone prototype and Variant B at `df2742e62e5b97777b3e018f6ef830eac6df9fdf`. Irregular harmonic radii form four semantic groups. An anchor is sampled from a selected path in each group. CSS and local JS associate controls and motion with the SVG. | Four real controls in reading order replace decorative particle markers. Explanations stay outside projected geometry. Static markup provides the concepts when scripts are absent. No sensor feed or pointer records are needed. |
| Doctrine drawing | Original generated SVG curves in `doctrine.py`. The independent reading illustration uses the contour vocabulary without duplicating the dimensional mark. | Decorative paths are excluded from the accessibility tree. Adjacent document headings and prose carry the argument. |
| Service illustrations | Four original line drawings in `build.py` use a shared 48-unit grid. Layered planes identify infrastructure, a monitor identifies managed IT, brackets identify software and a globe identifies domains and email. | SVGs are hidden from assistive technology. The service name, explanation and next action remain in visible text. |
| Duka and Paamoja product patterns | `build.py` generates offset quadrilaterals for Duka and linked quadratic curves for Paamoja. These original abstract decorations do not depict product features or production systems. | Decorative SVGs are hidden from assistive technology. Product names, development status and descriptions are independent of the drawings. |
| Interface accents | Typographic arrows and CSS rules authored in the candidate renderer and styles. No stock photographs, external icon library, product screenshot or third-party logo. | Navigation and service links use words. Motion controls expose a text name and state. No asset should be the only expression of availability. |
| Review images and demonstrations | Generated from the candidate by local browser capture. Official comparison uses the repository mark and locally supplied type. Review-only labels or pointer indicators do not modify the release design. | Screenshots document states. They are excluded from public output. The interactive preview and explanatory records remain the primary review media. |

The prototype is supplied as a visual reference. It is not bundled into the visitor application. Its SHA-256 is `3fda53a0b1f4787ecdea67d824e6c70bfc0e404cad41c68cf2d6ccfa01c6a943`.

## Typeface provenance and licence

The repository introduced the fonts in `ab3d914bf0cc2087aef2cfda172ce38dff8925a4`. The original `assets/css/fonts.css` identifies Latin WOFF2 subsets. Inspection of each WOFF2 name table and OS/2 weight confirms the following internal metadata. G2 reuses repository binaries without re-subsetting or conversion. The original subsetting process and upstream source-build byte equivalence remain unverified.

| Repository file under assets/fonts | Name, internal version and weight | Purpose, attribution and licence |
|---|---|---|
| `dm-serif-display/DMSerifDisplay-Regular.woff2` | DM Serif Display 5.200 • 400 | Emblem letterform and editorial emphasis. Adobe and Google LLC. [SIL Open Font License 1.1](https://github.com/google/fonts/blob/main/ofl/dmserifdisplay/OFL.txt), with reserved name Source. |
| `plus-jakarta-sans/PlusJakartaSans-Medium.woff2` | Plus Jakarta Sans 2.071 • 500 | Navigation, descriptive copy and controls. The Plus Jakarta Sans Project Authors. [SIL Open Font License 1.1](https://github.com/google/fonts/blob/main/ofl/plusjakartasans/OFL.txt). |
| `plus-jakarta-sans/PlusJakartaSans-SemiBold.woff2` | Plus Jakarta Sans 2.071 • 600 | Functional emphasis and hierarchy. Same authors and SIL OFL 1.1 as Medium. |

Keep the self-hosted files with `FontNotices.txt` in distributable packages. This file includes the current upstream copyright statements and full licence texts with normalised whitespace. It preserves the extra embedded DM Serif Display copyright statement because the years in the local binary and current upstream notice differ. The licence applies to fonts, independent of the site's own content or code. Retain notices, respect reserved names and review any future modifications separately. No font is sold by itself. Use local fallback stacks for delayed fonts and maintain text as text. Do not use font weight alone to encode state.

### SHA-256 of repository inputs

```text
8ccdea6917f4d542aaedb12c4457e58b216ec4a1b7ff45d56a54f30563d51b02  busara-labs-mark.svg
8a79b70b7b08184680e007bc4358cb3df4ffd094850ac21a3b3c87ac164e7890  busara-labs-mark-light.svg
fdf61e20fd2c0108e0ea28da4daca0035205b4b7fc031a3974b865b704de160a  DMSerifDisplay-Regular.woff2
bad081c8dbc15aed6c5e4cde5461914f7b3bdc295b7a7aed177e4beddb79bffa  PlusJakartaSans-Medium.woff2
8872bb5c9111df9bd3162c2394aee6354d782b13408a4dd5bbf65c48207206e6  PlusJakartaSans-SemiBold.woff2
```

The accompanying authenticated artifact manifest is the inventory of generated bytes for each variant. These input hashes support provenance checks and do not confer release approval.
