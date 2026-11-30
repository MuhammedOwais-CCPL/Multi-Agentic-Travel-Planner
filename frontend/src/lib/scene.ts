/**
 * Maps a destination (or free-text trip prompt) to a cinematic scene image from
 * /public/scenery. Used to make results "background changes according to
 * destination": Japan → temple, Iceland → aurora, Italy → coast, and so on.
 * Falls back to a city-night frame when nothing matches.
 */

const RULES: [RegExp, string][] = [
  [/japan|tokyo|kyoto|osaka|nara|fuji|chureito|sakura|kawaguchi/, "/scenery/japan-blossom.jpg"],
  [/iceland|reykjav|aurora|northern light/, "/scenery/aurora.jpg"],
  [/italy|rome|amalfi|venice|florence|positano|sicily/, "/scenery/coast.jpg"],
  [/greece|santorini|athens|mykonos|crete/, "/scenery/santorini.jpg"],
  [/dubai|abu dhabi|uae|qatar|doha/, "/scenery/dubai-night.jpg"],
  [/paris|france|lyon|nice/, "/scenery/paris.jpg"],
  [/desert|sahara|morocco|egypt|jordan|petra/, "/scenery/desert.jpg"],
  [/beach|bali|maldives|thailand|hawaii|tropic|island|phuket|caribbean/, "/scenery/tropical.jpg"],
  [/alps|switz|swiss|mountain|nepal|himalaya|patagonia|banff/, "/scenery/alps.jpg"],
  [/portugal|lisbon|porto|coast|seaside/, "/scenery/coast.jpg"],
];

export function sceneFor(text?: string | null): string {
  const t = (text ?? "").toLowerCase();
  for (const [re, img] of RULES) {
    if (re.test(t)) return img;
  }
  return "/scenery/tokyo-night.jpg";
}

/** Three-letter "passport code" derived from a destination label. */
export function destinationCode(label?: string | null): string {
  if (!label) return "WLD";
  const letters = label.replace(/[^a-zA-Z]/g, "");
  return (letters.slice(0, 3) || "WLD").toUpperCase();
}
