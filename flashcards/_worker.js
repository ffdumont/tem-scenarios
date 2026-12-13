// Worker Cloudflare Pages (mode avancé) : dialogue socratique des flash cards.
//
// - GET  /api/dialogue : dit si le dialogue est disponible (clé API configurée).
// - POST /api/dialogue : {carte: "<id>", dialogue: [{qui: "pilote"|"instr", txt}]}
//   -> {message, couverts: [n°], complet}
// - Tout le reste est servi tel quel par env.ASSETS (_routes.json limite d'ailleurs le
//   worker à /api/*).
//
// La réponse attendue est relue dans /cartes.js côté serveur : le navigateur n'envoie qu'un
// identifiant de carte et le dialogue, il ne peut pas faire passer un autre prompt.
// Le site est derrière Cloudflare Access : chaque requête porte l'adresse du membre connecté.
//
// Appel en HTTP brut : un _worker.js publié sans build tient en un seul fichier, sans le SDK.

const MODELE = "claude-opus-5-5";
const MAX_TOURS = 12;       // répliques du pilote et de l'instructeur, au total
const MAX_CARACTERES = 800; // par réplique du pilote

const TYPES = {reflexe: "Réflexe", signal: "Signaux faibles", decision: "Décision", tem: "TEM", methode: "Méthode"};

const SYSTEME = `Tu joues un instructeur de vol d'aéroclub. Un pilote d'avion léger (CTLS F-HBCT, moteur Rotax 912) s'entraîne aux réflexes avec une carte. Tu connais la réponse attendue, lui non.

Consignes pour ta prochaine réplique :
- Dialogue socratique, en français, en vouvoyant le pilote. Ne donne pas la réponse attendue, ni un point qu'il n'a pas encore trouvé.
- Reconnais en quelques mots ce qui est juste, puis pose UNE question qui l'oriente vers le point manquant le plus important. Le pilotage passe avant tout le reste.
- Si le pilote propose une action dangereuse ou contraire à la réponse attendue, dis-le clairement et demande-lui ce qui se passerait.
- Un point compte comme trouvé si le pilote l'exprime, même en d'autres mots ou en partie pour l'essentiel.
- N'invente ni valeur chiffrée ni procédure propre à l'avion. Si le pilote demande une valeur, renvoie-le au manuel de vol.
- Si le pilote sort du sujet de la carte, ramène-le à la carte en une phrase.
- Trois phrases au plus.
- Si tous les points sont trouvés, conclus en une ou deux phrases, sans nouvelle question.

"couverts" liste les numéros des points trouvés depuis le début du dialogue. "complet" vaut true quand tous les points sont trouvés.`;

const SCHEMA = {
  type: "object",
  properties: {
    message: {type: "string"},
    couverts: {type: "array", items: {type: "integer"}},
    complet: {type: "boolean"},
  },
  required: ["message", "couverts", "complet"],
  additionalProperties: false,
};

const json = (corps, statut = 200) =>
  new Response(JSON.stringify(corps), {status: statut, headers: {"content-type": "application/json; charset=utf-8", "cache-control": "no-store"}});

let cartesEnCache = null;
async function cartes(env, url) {
  if (cartesEnCache) return cartesEnCache;
  const r = await env.ASSETS.fetch(new Request(new URL("/cartes.js", url)));
  const t = await r.text();
  const liste = JSON.parse(t.slice(t.indexOf("["), t.lastIndexOf("]") + 1));
  cartesEnCache = new Map(liste.map(c => [c.id, c]));
  return cartesEnCache;
}

function consigne(c, dialogue) {
  return `Carte (${c.fiche}, ${TYPES[c.type] || c.type}) : « ${c.question} »

Points de la réponse attendue :
${c.reponse.map((p, i) => `${i + 1}. ${p}`).join("\n")}

Dialogue jusqu'ici :
${dialogue.map(d => (d.qui === "pilote" ? "Pilote : " : "Instructeur : ") + d.txt).join("\n")}`;
}

async function dialoguer(request, env) {
  let entree;
  try { entree = await request.json(); } catch { return json({erreur: "requête illisible"}, 400); }
  const c = (await cartes(env, request.url)).get(String(entree && entree.carte));
  if (!c) return json({erreur: "carte inconnue"}, 400);
  const dialogue = Array.isArray(entree.dialogue) ? entree.dialogue : [];
  if (!dialogue.length || dialogue.length > MAX_TOURS) return json({erreur: "dialogue trop long ou vide"}, 400);
  const propre = dialogue.map(d => ({
    qui: d && d.qui === "instr" ? "instr" : "pilote",
    txt: String(d && d.txt || "").slice(0, MAX_CARACTERES),
  }));
  if (propre[propre.length - 1].qui !== "pilote") return json({erreur: "la dernière réplique doit être celle du pilote"}, 400);

  const membre = request.headers.get("cf-access-authenticated-user-email") || "inconnu";
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: {
      "content-type": "application/json",
      "x-api-key": env.ANTHROPIC_API_KEY,
      "anthropic-version": "2026-10-21",
      "anthropic-beta": "server-side-fallback-2026-07-01",
    },
    body: JSON.stringify({
      model: MODELE,
      max_tokens: 4000,
      fallbacks: "default",
      system: SYSTEME,
      output_config: {effort: "low", format: {type: "json_schema", schema: SCHEMA}},
      messages: [{role: "user", content: consigne(c, propre)}],
    }),
  });
  const corps = await r.json().catch(() => null);
  if (!r.ok || !corps) {
    console.log(JSON.stringify({membre, carte: c.id, statut: r.status, erreur: corps && corps.error}));
    return json({erreur: r.status === 429 ? "trop de demandes" : "le service n'a pas répondu"}, r.status === 429 ? 429 : 502);
  }
  console.log(JSON.stringify({membre, carte: c.id, modele: corps.model, stop: corps.stop_reason, usage: corps.usage}));
  if (corps.stop_reason === "refusal") return json({message: "Je ne peux pas poursuivre sur ce point. Revenons à la carte.", couverts: [], complet: false});
  const texte = (corps.content || []).filter(b => b.type === "text").map(b => b.text).join("");
  let res;
  try { res = JSON.parse(texte); } catch { return json({erreur: "réponse illisible"}, 502); }
  const couverts = (Array.isArray(res.couverts) ? res.couverts : []).map(Number).filter(n => n >= 1 && n <= c.reponse.length);
  return json({message: String(res.message || ""), couverts, complet: res.complet === true});
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/dialogue") {
      if (request.method === "GET") return json({disponible: Boolean(env.ANTHROPIC_API_KEY)});
      if (request.method !== "POST") return json({erreur: "méthode non permise"}, 405);
      if (!env.ANTHROPIC_API_KEY) return json({erreur: "dialogue non configuré"}, 503);
      try { return await dialoguer(request, env); }
      catch (e) { console.log(String(e)); return json({erreur: "erreur interne"}, 500); }
    }
    return env.ASSETS.fetch(request);
  },
};
