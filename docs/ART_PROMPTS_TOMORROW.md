# Primordia v4.0 — Art-Prompts für morgen (21 Illustrationen)

Sobald das 5-Stunden-Kontingent des Bildgenerators wieder frei ist, können alle **20 Platzhalter** plus der ältere Interim-Entwurf `staphylococcus_aureus.png` in exakt demselben **Ernst Haeckel × Studio Ghibli**-Aquarellstil nachgeneriert werden.

Danach einfach `python build_all.py` ausführen — alle Karten, Bögen, Regelheft, POD-TIFFs, Website-Thumbnails und der Simulator aktualisieren sich automatisch!

> **Bereits fertig (9/30):** `fliegenpilz.png`, `penicillium_notatum.png`, `claviceps_purpurea.png`, `saccharomyces_cerevisiae.png`, `aspergillus_terreus.png`, `lentinula_edodes.png`, `ganoderma_lucidum.png`, `cordyceps_sinensis.png`, `Sambucus_nigra.png`.

---

## Gemeinsame Stil-Sperre (an jeden Prompt anhängen)

```text
Generate EXACTLY ONE square 1:1 image on your first attempt and reply ONLY with the saved file path. Do NOT generate multiple variations or extra versions.

Style: Botanical and scientific watercolor illustration in the combined style of Ernst Haeckel's Kunstformen der Natur and Studio Ghibli background art. Warm sunlit cream parchment watercolor paper background (#F6F2E8) with soft luminous golden-sage watercolor washes and delicate drifting light motes. Crisp fine sepia-brown ink linework with rich layered watercolor pigments, organic symmetry, and luminous depth. Square 1:1 composition, hero subject centered cleanly with airy light parchment breathing room near the upper corners (so top-left/top-right card badges never obscure key details). STRICTLY NO text, NO labels, NO letters, NO numbers, NO watermarks, NO borders, NO frames.
```

---

## Alle 21 verbleibenden Motive (`art/characters/<Dateiname>`)

### Pilze (2)
| Code | Karte | Zieldatei | Subject-Prompt |
|---|---|---|---|
| `PRM-C004` | Tolypocladium inflatum | `tolypocladium_inflatum.png` | Delicate alpine soil fungus *Tolypocladium inflatum* (source of cyclosporine) showing graceful translucent pearl-white and pale-amber filamentous hyphae branching into tiny swollen phialides releasing glowing cyan-gold micro-spores over mossy alpine humus, Haeckel micro-botanical watercolor. |
| `PRM-C010` | Zauberpilz | `psilocybe_cubensis.png` | Mystical golden-capped *Psilocybe cubensis* mushroom cluster with caramel-amber umbonate caps, slender ivory stems with delicate bluish-indigo bruising and lacy ring veils, subtle ethereal iridescent cyan-violet spore mist drifting softly in sunlit meadow moss. |

### Pflanzen (9)
| Code | Karte | Zieldatei | Subject-Prompt |
|---|---|---|---|
| `PRM-C013` | Weide | `salix_alba.png` | Graceful weeping white willow (*Salix alba*) boughs with silvery-green lance-shaped leaves, golden spring catkins, and textured willow bark curling subtly near a tranquil sunlit misty stream, delicate glowing dew motes. |
| `PRM-C015` | Chinarinde | `cinchona_officinalis.png` | Andean fever-bark tree (*Cinchona officinalis*) botanical specimen with richly textured reddish-brown curled bark curls at the base, glossy veined emerald leaves, and clusters of fragrant rose-pink tubular blossoms dusted with warm golden light. |
| `PRM-C019` | Tee | `camellia_sinensis.png` | Elegant tea plant (*Camellia sinensis*) botanical composition with glossy deep-jade serrated young leaves, tender silvery buds, and delicate white five-petaled camellia blossoms with glowing golden-amber stamen crowns. |
| `PRM-C016` | Rauwolfia | `rauvolfia_serpentina.png` | Indian snakeroot (*Rauvolfia serpentina*) showing its iconic twisting serpentine pale-ochre root below, whorled lush emerald leaves, and clustered vivid coral-crimson and white star-shaped tubular flowers. |
| `PRM-C017` | Purpur-Sonnenhut | `echinacea_purpurea.png` | Radiant purple coneflower (*Echinacea purpurea*) with spiky burnished copper-orange domed seed cones and graceful drooping magenta-violet petals surrounded by sunlit wildflower foliage and drifting golden motes. |
| `PRM-C020` | Mariendistel | `silybum_marianum.png` | Sculptural milk thistle (*Silybum marianum*) featuring marbled emerald-and-milk-white veined spiny leaves and proud regal amethyst-purple tufted flower heads glowing softly in warm herbal sunlight. |
| `PRM-C012` | Fingerhut | `digitalis_purpurea.png` | Towering foxglove (*Digitalis purpurea*) spire of pendulous spotted magenta-crimson bell blossoms lined with creamy speckled throats, dramatic forest-glade sunlight and subtle shimmering botanical aura. |
| `PRM-C014` | Schlafmohn | `papaver_somniferum.png` | Opium poppy (*Papaver somniferum*) with papery ruffled crimson-and-violet petals around a dark velvet center, sculptural glaucous blue-green crowned seed capsules glistening with tiny pearl-white latex droplets, dreamy golden mist. |
| `PRM-C018` | Gemeiner Bärlapp | `lycopodium_clavatum.png` | Ancient clubmoss (*Lycopodium clavatum*) creeping velvet-green mossy stems sending up twin forked upright golden strobili (spore cones) erupting in a shimmering luminous cloud of warm amber-gold spores (subtle fiery botanical sparkle). |

### Bakterien (10 — Haeckel-Aquarell-Mikrotafeln)
| Code | Karte | Zieldatei | Subject-Prompt |
|---|---|---|---|
| `PRM-C021` | Staphylococcus aureus *(Interim ersetzen)* | `staphylococcus_aureus.png` | Ernst Haeckel scientific watercolor micro-plate of *Staphylococcus aureus* — radiant translucent golden-amber spherical cocci arranged in ornate organic grape-like clusters with delicate cellular shading, fine sepia ink contours, floating in luminous pale-olive amber liquid with subtle micro-sparkles. |
| `PRM-C023` | Escherichia coli | `escherichia_coli.png` | Ernst Haeckel scientific watercolor micro-plate of *Escherichia coli* — sleek translucent emerald-and-teal rod-shaped bacilli gracefully swimming with delicate flowing sepia-ink peritrichous flagella filaments swirling like botanical tendrils through sunlit watery parchment. |
| `PRM-C025` | Lactobacillus rhamnosus | `lactobacillus_rhamnosus.png` | Ernst Haeckel scientific watercolor micro-plate of *Lactobacillus rhamnosus* — gentle harmonious chains of warm ivory-gold and soft celadon-green rounded bacilli glowing peacefully like symbiotic botanical pearls in a warm sunlit amber-mint fluid. |
| `PRM-C029` | Akkermansia muciniphila | `akkermansia_muciniphila.png` | Ernst Haeckel scientific watercolor micro-plate of *Akkermansia muciniphila* — delicate paired oval teal-turquoise and seafoam cells nestled calmly within swirling translucent pearlescent-amber protective mucus ribbons, peaceful protective symbiotic aesthetic. |
| `PRM-C022` | Streptomyces griseus | `streptomyces_griseus.png` | Ernst Haeckel scientific watercolor micro-plate of *Streptomyces griseus* — intricate branching filamentous soil-bacterium mycelium in warm silver-sage and slate-teal curling into delicate coiled chains of glowing pale-cyan antibiotic spores against mossy earth washes. |
| `PRM-C027` | Helicobacter pylori | `helicobacter_pylori.png` | Ernst Haeckel scientific watercolor micro-plate of *Helicobacter pylori* — sinuous curved cobalt-and-amber spiral bacilli propelled by graceful tufted whip-like polar flagella gliding through warm golden-ochre translucent waves with fine ink detailing. |
| `PRM-C028` | Salmonella enterica | `salmonella_enterica.png` | Ernst Haeckel scientific watercolor micro-plate of *Salmonella enterica* — dynamic crimson-copper and dark-teal rod bacilli trailing dramatic sweeping arrays of fine hairlike flagella in sweeping calligraphic currents across sunlit cream parchment. |
| `PRM-C024` | Clostridium botulinum | `clostridium_botulinum.png` | Ernst Haeckel scientific watercolor micro-plate of *Clostridium botulinum* — dramatic indigo-slate and violet-ochre anaerobic rods bearing luminous swollen terminal endospores (tennis-racket silhouette) radiating faint ethereal pale-violet neurotoxin mist. |
| `PRM-C026` | Treponema pallidum | `treponema_pallidum.png` | Ernst Haeckel scientific watercolor micro-plate of *Treponema pallidum* — razor-fine luminous silver-cyan and deep-cobalt tightly coiled corkscrew spirochetes weaving dramatically through delicate translucent cellular veil layers like Haeckel radiolarians. |
| `PRM-C030` | Mycobacterium tuberculosis | `mycobacterium_tuberculosis.png` | Ernst Haeckel scientific watercolor micro-plate of *Mycobacterium tuberculosis* — striking slender ruby-crimson and burnt-sienna acid-fast waxy rods intertwined in characteristic braided serpentine cords (cording pattern) glowing subtly on antique warm cream parchment. |
