// Everything brand-specific lives here, so a new film starts by editing one file.
// Take colours and type from the product's own site or app CSS, never from a guess.
export const BRAND = {
  name: "yourapp",
  url: "yourapp.com",
  tagline: "Say what it does in five words.",
  // the hook: one question or claim a stranger gets in two seconds
  hook: "Still doing this by hand?",
  line2: "There is a faster way.",
  claim: "One idea per beat.",
  colors: {
    ground: "#09090b", // the stage
    ink: "#f5f5f4", // main text
    dim: "#8a8a86", // secondary text
    accent: "#fa520f", // ONE accent, used only for the brand and the light of the hits
  },
  // The brand font: a woff2 in public/fonts, loaded before any frame renders.
  // Use a font you may use in video: Inter, Geist, Host Grotesk, Manrope and most
  // Google Fonts are free (OFL). Never the Mac's San Francisco (SF Pro): Apple's
  // licence does not cover films. weight: "100 900" for a variable font file,
  // or the file's own weight ("400", "600") for a static one; one entry per file.
  fontFamily: "Brand",
  fonts: [] as { file: string; weight: string; style?: string }[],
  // used until a font is set, and for any glyph the font lacks: free faces first,
  // then the browser's generic sans-serif
  fallback: 'Inter, "Noto Sans", "DejaVu Sans", "Liberation Sans", sans-serif',
};

export const FONT = BRAND.fonts.length ? `"${BRAND.fontFamily}", ${BRAND.fallback}` : BRAND.fallback;
