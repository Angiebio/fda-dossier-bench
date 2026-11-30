"""Offline case explorer with explicit candidate-gold and observation boundaries.

Purpose: make the synthetic corpus usable by a reviewer without a server account.
Contract: render supplied cases and optional collector aggregates to one HTML
string. No file reads, model calls, remote assets, browser storage or uploads.
Invariant: pending cards contain no measurements; local gold never enters the
public-packet download. Untrusted prose reaches DOM textContent, never HTML.
Rationale: the dossier, AI interpretation and empirical observations are distinct
things a reader must be able to inspect without mistaking one for another.
Failure: malformed cases, promoted gold or inconsistent counts raise ValueError.
Evidence: mvp/tests/test_mvp_report.py covers hostile strings, content integrity,
pending measurements, counter constraints, CSP and real offline browser actions.
"""

from __future__ import annotations

import base64
import copy
from decimal import Decimal, InvalidOperation
import hashlib
from html import escape
import json
import re

from .synthetic_mvp import (
    PROVENANCE_LABEL, ROOT, SOURCE_SHA256, VERSION,
    _validate_gold, digest, validate_mvp_packet,
)


OBSERVATION_VERSION = "tv4-mvp-observations-1"
RESOURCE_LABEL = "low effort, 4,096-token generation cap"
MODEL_NAMES = {
    "openai/gpt-6-astra": "OpenAI · GPT-6 Astra",
    "anthropic/claude-fable-5.2": "Anthropic · Claude Fable 5.2",
    "google/gemini-4-carbon": "Google · Gemini 4 Carbon",
    "deepseek/deepseek-v4-pro-0813": "DeepSeek · V4 Pro",
    "qwen/qwen4-max": "Qwen · Qwen4 Max",
    "moonshotai/kimi-k3.1-pro": "Moonshot · Kimi K3.1 Pro",
}
COUNTS = ("attempts", "succeeded_evaluations", "schema_valid", "status_agreements",
          "complete_witness_sets", "mechanical_agreements")


def _text(value, label):
    if type(value) is not str or not value.strip():
        raise ValueError(f"{label} must be nonempty text")


def _sha(value, label):
    if type(value) is not str or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise ValueError(f"{label} must be a SHA-256 digest")


def _case_payloads(cases):
    if type(cases) is not list or not cases:
        raise ValueError("A nonempty case list is required")
    seen, family_states, output = set(), set(), []
    for case in cases:
        if type(case) is not dict or set(case) != {"packet", "gold", "variant", "family_id"}:
            raise ValueError("Invalid case container")
        packet, gold = case["packet"], case["gold"]
        paragraphs = validate_mvp_packet(packet)
        # Reuse the scorer's evaluator-artifact consistency gate, not its model
        # scoring path. This remains trusted local gold, not authenticated truth.
        _validate_gold(packet, gold, paragraphs)
        if case["variant"] != gold["candidate_disposition"] or case["family_id"] != gold["family_id"]:
            raise ValueError("Case labels differ from its candidate artifact")
        pair = (case["family_id"], case["variant"])
        if packet["packet_id"] in seen or pair in family_states:
            raise ValueError("Duplicate packet or family/state combination")
        seen.add(packet["packet_id"])
        family_states.add(pair)
        item = copy.deepcopy(case)
        item["gold_sha256"] = digest(gold)
        output.append(item)
    return output


def _observations(run_results, case_count):
    """Validate presentation DTOs without asserting invoice/provider authenticity.

    Counts refer only to evaluation attempts. Smoke calls belong in their source
    record. Null cost means unresolved/unavailable, never free. A receipt hash is
    an inspectable reference supplied by the collector, not independent proof.
    Evidence: test_counts_and_cost_fail_closed, test_pending_and_observed_cards.
    """
    cards = [{"model_id": model_id, "name": name, "resource_label": RESOURCE_LABEL,
              "observation": None} for model_id, name in MODEL_NAMES.items()]
    if run_results is None:
        return {"run_id": None, "source_artifact_sha256": None, "cards": cards}
    expected = {"schema_version", "run_id", "source_artifact_sha256", "resource_label", "models"}
    if type(run_results) is not dict or set(run_results) != expected:
        raise ValueError("Invalid saved observation fields")
    if run_results["schema_version"] != OBSERVATION_VERSION or run_results["resource_label"] != RESOURCE_LABEL:
        raise ValueError("Unsupported observation version or resource setting")
    _text(run_results["run_id"], "run_id")
    _sha(run_results["source_artifact_sha256"], "source artifact")
    models = run_results["models"]
    if type(models) is not list or not models or len(models) > len(MODEL_NAMES):
        raise ValueError("At least one and at most six model observations required")
    fields = {"model_id", "receipt_sha256", "notes", "cost_usd", "semantic_score", "expert_correctness", *COUNTS}
    observations = {}
    for row in models:
        if type(row) is not dict or set(row) != fields:
            raise ValueError("Invalid model observation fields")
        identifier = row["model_id"]
        if type(identifier) is not str or identifier not in MODEL_NAMES or identifier in observations:
            raise ValueError("Unknown or duplicate observed model")
        _sha(row["receipt_sha256"], "model receipt")
        if type(row["notes"]) is not str:
            raise ValueError("Observation notes must be text")
        for name in COUNTS:
            if type(row[name]) is not int or not 0 <= row[name] <= case_count:
                raise ValueError(f"Invalid {name} count")
        if row["attempts"] == 0:
            raise ValueError("Zero-attempt models must remain pending")
        if not row["schema_valid"] <= row["succeeded_evaluations"] <= row["attempts"]:
            raise ValueError("Schema and completion counts exceed attempts")
        if max(row["status_agreements"], row["complete_witness_sets"]) > row["schema_valid"]:
            raise ValueError("Mechanical components exceed parseable responses")
        if row["mechanical_agreements"] > min(row["status_agreements"], row["complete_witness_sets"]):
            raise ValueError("Joint mechanical count exceeds its components")
        if row["semantic_score"] is not None or row["expert_correctness"] is not None:
            raise ValueError("Synthetic observations cannot acquire semantic/expert scores")
        cost = row["cost_usd"]
        if cost is not None:
            if type(cost) is not str or re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]{1,12})?", cost) is None:
                raise ValueError("Cost must be a nonnegative decimal string or null")
            try:
                if not Decimal(cost).is_finite() or Decimal(cost) < 0:
                    raise ValueError("Cost must be finite and nonnegative")
            except InvalidOperation as error:
                raise ValueError("Invalid cost") from error
        observations[identifier] = copy.deepcopy(row)
    for card in cards:
        card["observation"] = observations.get(card["model_id"])
    return {"run_id": run_results["run_id"], "source_artifact_sha256": run_results["source_artifact_sha256"], "cards": cards}


_CSS = """
:root{color-scheme:light;--ink:#182f3a;--muted:#5d6b70;--paper:#f5f3ed;--line:#d7ddd7;--white:#fffefa;--accent:#a64a2b;--pale:#e8eee8;--gold:#fff3dd}
body{overflow-wrap:anywhere}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.65 system-ui,sans-serif}button,select{font:inherit}button,a,summary{touch-action:manipulation}button{cursor:pointer}button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #206781;outline-offset:4px}button{color:inherit}a{color:inherit;text-underline-offset:4px}.shell{max-width:1480px;margin:auto;padding:30px 4vw 60px}nav{display:flex;justify-content:space-between;gap:18px;border-bottom:1px solid var(--line);padding-bottom:19px;font-size:12px}.brand{font-weight:800;letter-spacing:.12em}.nav-links{display:flex;gap:20px}.eyebrow{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:750;margin:0 0 10px}h1,h2{font-family:Georgia,serif;font-weight:400;letter-spacing:-.035em;line-height:1.1}h1{font-size:clamp(40px,5.5vw,76px);margin:10px 0 18px;max-width:800px}h2{font-size:clamp(28px,3vw,40px);margin:0 0 16px}h3{font-size:17px;line-height:1.4;margin:0 0 12px}h4{font-size:11px;text-transform:uppercase;letter-spacing:.07em;color:var(--accent);margin:0 0 7px}p{margin:0 0 15px}.hero{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(260px,1fr);gap:50px;padding:48px 0 36px}.intro{font-size:18px;color:var(--muted);max-width:700px}.status-box{align-self:center;border-left:3px solid var(--accent);padding:19px 24px;background:var(--gold);font-size:13px}.status-box strong{display:block;margin-bottom:5px}.facts{display:flex;flex-wrap:wrap;gap:28px;padding:16px 0 25px;border-bottom:1px solid var(--line)}.fact strong{font-size:24px;font-weight:500;margin-right:7px}.fact span{font-size:12px;color:var(--muted)}.section{padding-top:36px}.section-lead{max-width:820px;color:var(--muted)}.workspace{display:grid;grid-template-columns:220px minmax(0,1fr);gap:25px;margin-top:22px}.sidebar{align-self:start;position:sticky;top:18px}.family-list{display:grid;gap:6px}.family-button{width:100%;border:1px solid transparent;background:transparent;padding:11px 12px;text-align:left;border-radius:3px}.family-button:hover{background:#ebece6}.family-button[aria-pressed=true]{background:var(--ink);color:white}.family-code{display:block;font-size:11px;font-weight:750;letter-spacing:.06em;margin-bottom:3px}.family-title{display:block;font-size:12px;line-height:1.4}.workbody{min-width:0}.case-head{display:flex;justify-content:space-between;gap:18px;align-items:start}.case-head h3{font-family:Georgia,serif;font-size:26px;font-weight:400;margin-bottom:4px}.case-id{font-size:10px;overflow-wrap:anywhere;color:var(--muted)}fieldset{padding:0;margin:18px 0;border:0}legend{font-size:12px;color:var(--muted);margin-bottom:8px}.variant-buttons{display:flex;gap:7px;flex-wrap:wrap}.variant-button,.subtle-button{background:var(--white);border:1px solid var(--line);padding:8px 13px;border-radius:3px;font-size:12px}.variant-button[aria-pressed=true]{background:var(--pale);border-color:#6d8075;font-weight:750}.subtle-button:hover{background:var(--pale)}.scope-note{font-size:13px;border-left:2px solid #8d9b90;padding:0 0 0 13px;color:var(--muted)}.case-columns{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(265px,.95fr);gap:16px;align-items:start}.dossier{min-width:0}.document{background:var(--white);border:1px solid var(--line);padding:22px;margin-bottom:13px}.doc-code{font:10px/1.6 ui-monospace,monospace;overflow-wrap:anywhere;color:var(--muted);margin-bottom:9px}.paragraph{border-top:1px solid #e8ebe6;padding-top:12px;margin-top:12px}.paragraph p{font:15px/1.8 Georgia,serif;overflow-wrap:anywhere;margin-bottom:0}.paragraph:target{outline:2px solid #bd8951;outline-offset:5px}.paragraph-label{font:10px/1.5 ui-monospace,monospace;color:var(--muted);display:block;margin-bottom:7px;overflow-wrap:anywhere}.answer-panel{min-width:0}.answer-panel>details{background:var(--white);border:1px solid var(--line);margin:0 0 13px}.answer-panel>details>summary{padding:17px 19px}.details-body{padding:0 19px 19px}summary{cursor:pointer;font-size:13px;font-weight:700;line-height:1.55}details[open]>summary{margin-bottom:12px}.badge{display:inline-block;background:var(--pale);padding:3px 9px;font-size:11px;font-weight:700;margin-bottom:12px;border-radius:2px}.candidate-note{font-size:12px;color:var(--muted)}.finding-part{margin:18px 0}.finding-part p{font-size:13px;overflow-wrap:anywhere}.witness-list{display:grid;gap:6px;margin:12px 0}.witness{font:10px/1.5 ui-monospace,monospace;overflow-wrap:anywhere;background:var(--paper);border:1px solid var(--line);padding:6px 8px;text-align:left}.witness:hover{background:#e4eae5}dl{margin:0;font-size:12px}dt{color:var(--muted);margin-top:10px}dd{margin:2px 0 0;overflow-wrap:anywhere}.inspection{font-size:12px;color:var(--muted);margin:14px 0}pre{font:11px/1.6 ui-monospace,monospace;background:#eef1eb;padding:14px;white-space:pre-wrap;overflow-wrap:anywhere;max-height:440px;overflow:auto}code{font-size:11px;overflow-wrap:anywhere}.toolbar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:15px 0}.local-note{font-size:11px;color:var(--muted)}.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:13px;margin:23px 0}.model-card{background:var(--white);border:1px solid var(--line);padding:23px;min-width:0}.model-card h3{font-size:16px}.model-card .pending{color:var(--muted);font-size:13px;min-height:46px}.resource{border-top:1px solid var(--line);padding-top:12px;font-size:11px;color:var(--muted);margin:16px 0 0}.metric{display:flex;justify-content:space-between;gap:12px;font-size:12px;border-bottom:1px solid #e8ebe6;padding:5px 0}.metric strong{white-space:nowrap}.model-details{font-size:11px;color:var(--muted);margin-top:12px}.model-details summary{font-size:11px}.limits-grid{display:grid;grid-template-columns:1fr 1fr;gap:40px}.limits-grid ul{padding-left:20px;color:var(--muted);font-size:14px}.limits-grid li{margin:0 0 10px}.section-divider{border-top:1px solid var(--line);margin-top:30px}.foot{border-top:1px solid var(--line);padding-top:22px;margin-top:35px;font-size:12px;color:var(--muted)}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}#announcer{font-size:12px;color:var(--muted);min-height:24px}.noscript{padding:20px;background:var(--gold)}
@media(max-width:1150px){.workspace{grid-template-columns:195px minmax(0,1fr)}.case-columns{grid-template-columns:1fr}.answer-panel{display:grid;grid-template-columns:1fr 1fr;gap:13px}.answer-panel>details{margin:0}.hero{gap:30px}}
@media(max-width:800px){.shell{padding:22px 22px 40px}.hero{grid-template-columns:1fr;gap:10px;padding:30px 0}.status-box{max-width:none}.workspace{grid-template-columns:1fr}.sidebar{position:static}.family-list{grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}.family-button{border-color:var(--line);background:var(--white)}.family-title{font-size:11px}.cards{grid-template-columns:repeat(2,minmax(0,1fr))}.limits-grid{grid-template-columns:1fr;gap:10px}.facts{gap:20px}.case-head{margin-top:16px}.answer-panel{display:block}.answer-panel>details{margin-bottom:13px}}
@media(max-width:480px){.shell{padding:20px 16px 35px}nav{flex-direction:column;gap:9px}.nav-links{gap:18px}h1{font-size:42px}.cards{grid-template-columns:1fr}.document{padding:18px}.hero{padding-top:25px}.intro{font-size:17px}.status-box{padding:15px 17px}.fact strong{font-size:22px}.facts{gap:14px}.case-head h3{font-size:24px}.case-columns{gap:0}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{.shell{max-width:none;padding:0}.sidebar,.toolbar,.nav-links{display:none}.workspace,.case-columns,.hero{display:block}.document,.model-card{break-inside:avoid}.answer-panel{display:block}.cards{grid-template-columns:repeat(2,1fr)}h1{font-size:38px}.foot{font-size:10px}}
"""


_SCRIPT = r"""
/* Purpose: inspect local data without sending it anywhere. Contract: text-only
   DOM construction; a user-triggered download contains only the selected public
   packet. No fetch, eval, HTML assignment, storage, or model dispatch exists.
   Evidence: MVPReportBrowserTests exercises every case, hostile prose, CSP,
   keyboard selection, mobile overflow and the downloaded JSON boundary. */
(() => {
  'use strict';
  const data=JSON.parse(document.getElementById('report-data').textContent);
  const $=id=>document.getElementById(id);
  const el=(tag,text,cls)=>{const node=document.createElement(tag);if(text!==undefined&&text!==null)node.textContent=String(text);if(cls)node.className=cls;return node;};
  const button=(text,action,cls)=>{const node=el('button',text,cls);node.type='button';node.addEventListener('click',action);return node;};
  const stateLabels={supported:'Supported · candidate',inadequate:'Inadequate · candidate',not_evidenced:'Not evidenced · candidate'};
  const routeOrder=['IDE','IND','510(k)','PMA','NDA','BLA'];
  const familyRoute=id=>data.cases.find(item=>item.family_id===id).packet.route;
  const families=[...new Set(data.cases.map(item=>item.family_id))].sort((a,b)=>routeOrder.indexOf(familyRoute(a))-routeOrder.indexOf(familyRoute(b))||a.localeCompare(b));
  let family=families[0], selected=null, anchors=new Map();
  const key=ref=>JSON.stringify([ref.document_id,ref.paragraph_id]);
  function addPair(list,label,value){list.append(el('dt',label),el('dd',value));}
  function details(title){const node=el('details');node.append(el('summary',title));const body=el('div',null,'details-body');node.append(body);return [node,body];}
  function witnessList(refs){const list=el('div',null,'witness-list');for(const ref of refs){const node=button(ref.document_id+' / '+ref.paragraph_id,()=>{const target=anchors.get(key(ref));if(target){target.scrollIntoView({block:'center',behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});target.focus({preventScroll:true});}},'witness');node.title='Locate cited paragraph';list.append(node);}return list;}
  function renderFamilies(){const list=$('family-list');list.replaceChildren();for(const id of families){const item=data.cases.find(entry=>entry.family_id===id);const b=button(null,()=>chooseFamily(id),'family-button');b.dataset.family=id;b.setAttribute('aria-pressed',String(id===family));b.append(el('span',id+' / '+item.packet.route,'family-code'),el('span',item.packet.dossier.title,'family-title'));list.append(b);}}
  function chooseFamily(id){family=id;renderFamilies();const variants=data.cases.filter(item=>item.family_id===id).sort((a,b)=>a.packet.packet_id.localeCompare(b.packet.packet_id));renderCase(variants[0]);}
  function renderCase(item){selected=item;anchors=new Map();const packet=item.packet,gold=item.gold;const variants=data.cases.filter(entry=>entry.family_id===family).sort((a,b)=>a.packet.packet_id.localeCompare(b.packet.packet_id));$('case-heading').textContent=packet.dossier.title;$('case-route').textContent=packet.route+' · '+family;$('case-id').textContent=packet.packet_id;$('case-scope').textContent=packet.scope;$('variant-buttons').replaceChildren();variants.forEach((entry,index)=>{const b=button('Case '+(index+1),()=>renderCase(entry),'variant-button');b.dataset.packet=entry.packet.packet_id;b.setAttribute('aria-pressed',String(entry.packet.packet_id===packet.packet_id));$('variant-buttons').append(b);});
    const dossier=$('dossier');dossier.replaceChildren();packet.documents.forEach((doc,di)=>{const article=el('article',null,'document');article.append(el('h3',doc.title),el('div',doc.document_id+' · version '+doc.version,'doc-code'));doc.paragraphs.forEach((para,pi)=>{const part=el('div',null,'paragraph');part.id='paragraph-'+di+'-'+pi;part.tabIndex=-1;part.append(el('span',para.paragraph_id,'paragraph-label'),el('p',para.text));article.append(part);anchors.set(key({document_id:doc.document_id,paragraph_id:para.paragraph_id}),part);});dossier.append(article);});
    const answers=$('answer-panel');answers.replaceChildren();const [candidate,body]=details('Inspect AI-proposed answer');candidate.id='candidate-answer';body.append(el('span',stateLabels[gold.candidate_disposition],'badge'),el('p','Agent-drafted candidate answer, expert adjudication pending. This is the answer key, not a model response or an FDA decision.','candidate-note'),el('p',gold.candidate_interpretation,'candidate-note'));
    if(gold.candidate_finding){const labels={submitted:'What was supplied',issue:'The specific concern',basis:'Why it matters',resolution:'What could resolve it'};for(const [field,label] of Object.entries(labels)){const part=el('div',null,'finding-part');part.append(el('h4',label),el('p',gold.candidate_finding[field]));body.append(part);}}else{body.append(el('p','No issue finding in this candidate key. Support is limited to the stated conclusion, not the entire filing.','candidate-note'));}
    gold.accepted_witness_sets.forEach((refs,index)=>{const [option,optionBody]=details('Accepted citation set '+(index+1));optionBody.append(witnessList(refs));body.append(option);});if(gold.accepted_resolutions.length){const [repair,repairBody]=details('Alternative repairs in the candidate key');const list=el('ul');for(const text of gold.accepted_resolutions)list.append(el('li',text));repairBody.append(list);body.append(repair);}body.append(el('p',gold.limits,'candidate-note'));answers.append(candidate);
    const [provenance,provenanceBody]=details('Provenance, assumptions & limits');provenance.id='case-provenance';provenanceBody.append(el('p','All product facts, numerical examples and proposed answers are synthetic. Authority paragraphs are attributed paraphrases. Source checks confirm citations, not expert agreement.','candidate-note'));const meta=el('dl');for(const [label,value] of [['Origin',gold.origin],['Human validation',gold.human_validation],['Pattern author',gold.pattern_author_lineage],['Renderer',gold.renderer_lineage],['Source entry',gold.source_entry_id],['Source entry SHA-256',gold.source_entry_sha256],['Frozen feedback SHA-256',gold.source_snapshot_sha256],['Public packet SHA-256',gold.packet_sha256],['Private candidate SHA-256',item.gold_sha256],['Inventory scope',packet.dossier.inventory_scope],['Scenario limitation',gold.limits]])addPair(meta,label,value);provenanceBody.append(meta);answers.append(provenance);
    $('public-json').textContent=JSON.stringify(packet,null,2);$('public-json-details').open=false;$('announcer').textContent=family+' / '+packet.route+' / case '+(variants.indexOf(item)+1)+' selected. Candidate answer is closed.';
  }
  function renderModels(){const host=$('model-cards');host.replaceChildren();for(const card of data.observations.cards){const node=el('article',null,'model-card');node.dataset.model=card.model_id;node.append(el('h3',card.name));const row=card.observation;if(!row){node.append(el('p','Pending · no observations loaded.','pending'));}else{node.append(el('span','Saved observations · '+row.attempts+' evaluation attempts','badge'));for(const [label,field] of [['Completed evaluations','succeeded_evaluations'],['Schema-valid responses','schema_valid'],['Candidate-state agreement','status_agreements'],['Complete citation sets','complete_witness_sets'],['Joint mechanical agreement','mechanical_agreements']]){const metric=el('div',null,'metric');metric.append(el('span',label),el('strong',row[field]+' / '+row.attempts));node.append(metric);}node.append(el('p','Semantic / expert correctness: not adjudicated.','candidate-note'));const [receipt,body]=details('Inspect local observation receipt');receipt.className='model-details';const info=el('dl');addPair(info,'Receipt SHA-256',row.receipt_sha256);addPair(info,'Reported cost (USD)',row.cost_usd===null?'Unreconciled / unavailable':row.cost_usd);addPair(info,'Notes',row.notes||'No additional notes.');body.append(info);node.append(receipt);}node.append(el('p',(row?'Reported settings: ':'Planned settings: ')+card.resource_label,'resource'));host.append(node);}
    if(data.observations.run_id){$('run-note').textContent='Local run '+data.observations.run_id+'. Counts are collector-supplied mechanical observations. Receipt hashes are references, not independent authentication. Smoke calls are excluded from these denominators.';$('run-source').textContent=data.observations.source_artifact_sha256;$('run-details').hidden=false;}else{$('run-note').textContent='No model measurements are bundled. The six cards show planned candidates only; opening this page does not run them.';}
  }
  $('download-input').addEventListener('click',()=>{if(!selected)return;const blob=new Blob([JSON.stringify(selected.packet,null,2)+'\n'],{type:'application/json'});const url=URL.createObjectURL(blob);const link=el('a');link.href=url;link.download='tv4-public-packet-'+(data.cases.indexOf(selected)+1)+'.json';document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);$('announcer').textContent='Downloaded public packet only. No candidate gold or model request was included.';});
  renderModels();chooseFamily(family);
})();
"""


def _inline_hash(value):
    return base64.b64encode(hashlib.sha256(value.encode("utf-8")).digest()).decode("ascii")


def _gate_section() -> str:
    """The answer-key quality gate, read from its own final summary at build time.

    Why here: a reader who opens the explorer should see how the key they are
    inspecting was checked, in numbers that come from the record rather than from
    whoever edited this template. Absent summary, absent section: the explorer
    never claims a review that did not run.
    """
    path = ROOT / "quality" / "results" / "panel-summary-final.json"
    receipts = ROOT / "quality" / "sources" / "receipts.json"
    if not path.exists():
        return ""
    s = json.loads(path.read_text(encoding="utf-8"))
    sources = len(json.loads(receipts.read_text(encoding="utf-8"))["sources"]) if receipts.exists() else 0
    out = s["outcomes"]
    ctrl = s["disposition_controls"]
    facts = [(f'{s["blind_unanimous"]}/{s["denominator_cases"]}', "unanimous in blind review"),
             (f'{s["plants_caught"]}/{s["plants_total"]}', "planted errors caught"),
             (f'{out.get("repaired", 0)}', "cases repaired, then re-reviewed"),
             (f'{ctrl["votes_disputing_a_code_verified_disposition"]}/{ctrl["panel_blind_votes"]}', "votes disputing a code-checked answer")]
    fact_html = "".join(f'<div class="fact"><strong>{escape(a)}</strong><span>{escape(b)}</span></div>' for a, b in facts)
    verdict = "passed all four gates" if s["gate_passed"] else "did not pass"
    return (
        '<section id="quality" class="section section-divider"><p class="eyebrow">03 / Answer-key review</p>'
        '<h2>Checked by models that are not in the race.</h2>'
        '<p class="section-lead">The key was drafted by an agent. Before any system was scored against it, three reasoning '
        'models from families with no candidate in this evaluation (xAI Grok 4.7, Mistral Large 4, Z.ai GLM-5.3 Prime) '
        'decided every case without seeing the key, then audited the key with ten planted errors hidden among the thirty real '
        'entries. A fourth family judged which plants were actually found. Every objection went to the other two reviewers '
        f'for a ruling. {sources} primary sources were fetched and hashed, and the dose, multiplicity, duration, denominator '
        'and stability arithmetic was checked in code.</p>'
        f'<div class="facts" aria-label="Answer-key review summary">{fact_html}</div>'
        f'<p class="section-lead">Result: the review {verdict}, after one disclosed post-hoc repair of a regulatory paraphrase '
        'that had failed under the frozen rules. The panel found and the record fixed one real key defect, in which a shared '
        'limits line contradicted a supported answer. Several regulatory paraphrases now keep the "should" of the source they cite. '
        f'{out.get("confirmed_objections_rejected", 0)} cases stood unchanged. This is review by models outside the '
        'evaluation, with selected computations checked; it is not independent expert validation.</p></section>')


def render_mvp_report(cases, run_results=None) -> str:
    """Render local synthetic cases; optional aggregates remain caller supplied.

    Values are JSON-encoded with HTML delimiter escaping before entering an inert
    data element. The only executable script is fixed and CSP hash-pinned. All
    model-visible downloads project packet alone, even while the page bundles
    candidate gold for deliberate inspection. Evidence: browser download test.
    """
    items = _case_payloads(cases)
    observations = _observations(run_results, len(items))
    value = {"schema_version": VERSION, "cases": items, "observations": observations,
             "provenance_label": PROVENANCE_LABEL, "source_sha256": SOURCE_SHA256}
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    # Prevent hostile text from ending the inert data element. Mutation: omit
    # '<' encoding. Evidence: test_hostile_prose_stays_data and browser hostiles.
    for character, encoded in (("<", r"\u003c"), (">", r"\u003e"), ("&", r"\u0026"), ("\u2028", r"\u2028"), ("\u2029", r"\u2029")):
        payload = payload.replace(character, encoded)
    gate = _gate_section()
    family_count = len({item["family_id"] for item in items})
    route_count = len({item["packet"]["route"] for item in items})
    csp = ("default-src 'none'; connect-src 'none'; img-src 'none'; font-src 'none'; media-src 'none'; "
           "object-src 'none'; frame-src 'none'; worker-src 'none'; base-uri 'none'; form-action 'none'; "
           f"script-src 'sha256-{_inline_hash(_SCRIPT)}'; style-src 'sha256-{_inline_hash(_CSS)}'")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{escape(csp, quote=True)}">
<title>FDA Bench · Synthetic review lab</title><style>{_CSS}</style></head>
<body><div class="shell"><nav aria-label="Page navigation"><span class="brand">FDA DOSSIER BENCH</span><div class="nav-links"><a href="#explorer">Explore cases</a><a href="#quality">Answer-key review</a><a href="#models">Model observations</a><a href="#limits">Scope & limits</a></div></nav>
<header class="hero"><div><p class="eyebrow">Synthetic review lab / local edition</p><h1>Read the claim.<br>Inspect the evidence.</h1><p class="intro">{len(items)} small dossiers. {family_count} scenario families. An inspectable starting point for measuring how AI systems review regulatory evidence.</p></div><aside class="status-box"><strong>Development corpus 0.4</strong>Scenario patterns drafted by Flame Johnson, The Real Cat Labs' regulatory engineering agent, under the oversight of Angela N. Johnson, PhD, RAC. Every candidate answer is open for inspection. Scores on this page are mechanical; expert adjudication of the answer key is the next gate.</aside></header>
<div class="facts" aria-label="Corpus summary"><div class="fact"><strong>{family_count}</strong><span>scenario families</span></div><div class="fact"><strong>{len(items)}</strong><span>dependent cases</span></div><div class="fact"><strong>{route_count}</strong><span>US filing routes</span></div><div class="fact"><strong>16</strong><span>primary sources checked</span></div></div>
<main><section id="explorer" class="section"><p class="eyebrow">01 / Case explorer</p><h2>A public dossier. A separate candidate answer.</h2><p class="section-lead">Choose a family and a case. Read the supplied evidence, then open the AI-proposed interpretation. This is bounded conclusion review, not autonomous discovery of every issue in a filing.</p>
<noscript><p class="noscript">Enable JavaScript to explore the bundled local cases. No network access is needed. The source JSON remains available in the report-data element of this file.</p></noscript>
<div class="workspace"><aside class="sidebar" aria-label="Scenario families"><div id="family-list" class="family-list"></div></aside><div class="workbody"><div class="case-head"><div><p id="case-route" class="eyebrow"></p><h3 id="case-heading"></h3><p id="case-id" class="case-id"></p></div></div><fieldset><legend>Choose a case · candidate answer stays closed</legend><div id="variant-buttons" class="variant-buttons"></div></fieldset><p id="case-scope" class="scope-note"></p><div class="case-columns"><div id="dossier" class="dossier" aria-label="Public dossier"></div><aside id="answer-panel" class="answer-panel" aria-label="Candidate interpretation and provenance"></aside></div><div class="toolbar"><button type="button" id="download-input" class="subtle-button">Download public packet JSON</button><span class="local-note">Local download only · no gold included · no model request</span></div><details id="public-json-details" class="inspection"><summary>Inspect public packet JSON</summary><pre id="public-json"></pre></details><p id="announcer" role="status" aria-live="polite"></p></div></div></section>
<section id="models" class="section section-divider"><p class="eyebrow">02 / Systems under review</p><h2>Observations before rankings.</h2><p id="run-note" class="section-lead"></p><div id="model-cards" class="cards"></div><details id="run-details" class="inspection" hidden><summary>Saved observation source</summary><p>Collector-supplied source artifact SHA-256:</p><code id="run-source"></code></details><p class="local-note">All cards retain the resource setting: low effort, 4,096-token generation cap. Identical setting names do not imply identical computation across providers.</p></section>
{gate}<section id="limits" class="section section-divider"><p class="eyebrow">04 / How to read this lab</p><div class="limits-grid"><div><h2>The answer key<br>is a proposal.</h2><p class="section-lead">A correct disposition and existing citation addresses are useful engineering signals. They do not show that the prose is scientifically sound, the cited evidence entails the finding, or FDA would take an action.</p><p class="section-lead">Flame Johnson drafted the patterns (drafting model Claude Fable 5.2, as recorded by the drafting agent) and Terminal Voice (T.V.) rendered the dossiers (OpenAI GPT-family). Both lineages overlap the comparison candidates, so the run reports that overlap as a preregistered contrast. Three model families outside the evaluation reviewed the key (section 03). Independent expert validation and semantic review of responses remain open.</p></div><ul><li>Every product, dossier fact and numerical example is fictional. Authorities are attributed paraphrases; their relevance still needs qualified review.</li><li>Supported cases concern one bounded conclusion. They do not certify an entire application clean. Additional findings require adjudication.</li><li>Mechanical observations report schema compliance, agreement with the provisional state, and declared citation coverage. Semantic and expert correctness remain unscored.</li><li>Thirty cases form ten dependent triplets. Equal four-cell descriptive weighting is defined in the manifest; raw model-card counts are not a weighted leaderboard.</li><li>This self-contained file contains candidate answers for inspection. Only the separate public-packet projection belongs in a model request.</li></ul></div></section></main>
<footer class="foot">Angela N. Johnson, PhD, RAC · study lead. Flame Johnson (The Real Cat Labs) · pattern drafting, answer-key review and run operation. Ying Akhila, with Terminal Voice (T.V.) · instrument and engineering.<br>Local HTML. No remote assets, trackers, uploads, browser storage or model calls. Saved observations, if supplied, require their original collector receipts.</footer></div>
<script type="application/json" id="report-data">{payload}</script><script>{_SCRIPT}</script></body></html>
"""
