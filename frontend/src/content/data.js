// Content shared by more than one page.
export const SKIN_TYPES = [
  { id: "oily", name: "Oily", pic: "type-oily", c: "sky", line: "Shiny by lunchtime, everywhere.",
    signs: ["Shine all over the face by midday", "Pores look larger, especially around the nose", "Makeup and sunscreen slide off in the heat"],
    plan: ["Gel cleanser and an oil-free moisturizer", "Niacinamide, or salicylic acid when breakouts show up", "A sunscreen with a matte, gel finish"] },
  { id: "dry", name: "Dry", pic: "type-dry", c: "peach", line: "Tight after washing, flaky in winter.",
    signs: ["Skin feels tight a few minutes after washing", "Flaky or rough patches, worse in cold weather", "Fine lines show up more easily"],
    plan: ["A hydrating cleanser with no sulfates", "Hyaluronic acid, ceramides and squalane", "A richer moisturizer at night"] },
  { id: "combination", name: "Combination", pic: "type-combo", c: "lilac", line: "Oily T-zone, calm or dry cheeks.",
    signs: ["Forehead, nose and chin get oily", "Cheeks stay normal or feel dry", "Changes a lot between summer and winter"],
    plan: ["Light layers over the whole face", "Treatment aimed at the T-zone only", "A balanced sunscreen that is not greasy"] },
  { id: "normal", name: "Normal", pic: "type-normal", c: "mint", line: "Comfortable most days. Lucky you.",
    signs: ["Feels comfortable from morning to night", "Few visible pores, little shine", "Rarely reacts to new products"],
    plan: ["A short routine that protects what already works", "One antioxidant in the morning", "Sunscreen every single day"] },
];

export const FAMILIES = [
  { name: "Hydrators", pic: "ing-hydrators", c: "sky", ex: "Hyaluronic acid, glycerin, panthenol", does: "Pull water into the skin and hold it there.", when: "Morning and night", who: "Everyone, including oily skin" },
  { name: "Exfoliants", pic: "ing-exfoliants", c: "pink", ex: "Salicylic, glycolic and lactic acid", does: "Loosen dead cells and clear out pores.", when: "Night, 2 to 3 times a week", who: "Oily, acne-prone or dull skin" },
  { name: "Antioxidants", pic: "ing-antiox", c: "yellow", ex: "Vitamin C, niacinamide", does: "Brighten skin and help fade dark marks.", when: "Morning, under sunscreen", who: "Uneven tone, dark spots" },
  { name: "Retinoids", pic: "ing-retinoids", c: "lilac", ex: "Retinol", does: "Speed up skin renewal while you sleep.", when: "Night only", who: "Not during pregnancy or breastfeeding" },
  { name: "Soothers", pic: "ing-soothers", c: "mint", ex: "Centella, ceramides, aloe vera", does: "Calm redness and repair the skin barrier.", when: "Morning and night", who: "Sensitive or irritated skin" },
  { name: "Sunscreens", pic: "ing-sunscreens", c: "peach", ex: "Mineral SPF 30, gel SPF 50", does: "Protect every other step from being undone by the sun.", when: "Every morning, last step", who: "Everyone, every day" },
];

export const COMPARE = [
  ["Looks at your actual skin (photo)", 1, 0, 0],
  ["Asks about allergies", 1, 0, 0],
  ["Checks ingredients against each other", 1, 0, 0],
  ["Recommends ingredients, not a brand", 1, 0, 1],
  ["Explains why each step is there", 1, 0, 1],
  ["Changes the routine in pregnancy", 1, 0, 0],
  ["Free", 1, 1, 1],
];

export const TEAM = [
  { name: "Noor Fatima", id: "2023-BS-SE-026", role: "Requirements, documentation and interface design", c: "pink" },
  { name: "Rimsha Liaqat", id: "2023-BS-SE-164", role: "AI model, image processing and testing", c: "mint" },
  { name: "Ali Akbar", id: "2023-BS-SE-042", role: "Back end, database and deployment", c: "sky" },
];
