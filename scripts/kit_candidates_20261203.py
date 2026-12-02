#!/usr/bin/env python3
"""次に作る OSS 日本語導入キットの候補を実測で選ぶ（2026-12-03 ユーザー「日本語の情報が少なく、検索される OSS を実測で選んで」）。
  1) 検索の数: Google 広告 GenerateKeywordHistoricalMetrics（日本・日本語・Google 検索）で「<名前>」「<名前> 日本語」の月間検索数
  2) 日本語の情報の量: Qiita API の記事数（total-count。鍵なしは1時間60回なので、検索の多い順に上位だけ）
  /usr/bin/python3 scripts/kit_candidates_20261203.py volume   → outputs/kit_candidates_20261203/volume.json
  /usr/bin/python3 scripts/kit_candidates_20261203.py qiita N  → 検索の多い順に N 件の Qiita 記事数（qiita.json に足す）
  /usr/bin/python3 scripts/kit_candidates_20261203.py report   → ranking.md"""
import json, os, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'outputs', 'kit_candidates_20261203')
# 業務で使う自前設置の OSS（awesome-selfhosted の業務向け・GitHub で人気のもの）。キット済み28点と、既に別の受け皿がある Twenty は除く。
C = """Nextcloud Mattermost Rocket.Chat Zulip Odoo ERPNext Dolibarr InvoiceNinja Akaunting Kimai Redmine OpenProject Taiga Wekan Focalboard Plane
Huly AppFlowy AFFiNE Outline BookStack Wiki.js Joplin Trilium HedgeDoc Etherpad ONLYOFFICE Collabora Mayan-EDMS Seafile Immich PhotoPrism Gitea Forgejo
Metabase Superset Redash Grafana Uptime-Kuma n8n Node-RED Activepieces Windmill ToolJet Directus Strapi Ghost Mautic Chatwoot osTicket GLPI Snipe-IT iTop
Cal.com Easy!Appointments Jitsi BigBlueButton Keycloak Authentik Vaultwarden Passbolt Syncthing MinIO Plausible Umami Matomo PostHog Typebot Formbricks
LimeSurvey Kanboard Penpot Excalidraw Stirling-PDF Mailcow Rallly Dify Open-WebUI AnythingLLM LibreChat Flowise Langflow RAGFlow LocalAI OrangeHRM
SuiteCRM Vtiger InvenTree Grocy Firefly-III Actual-Budget Lago Pretix Medusa Saleor Sylius PrestaShop Bagisto Documenso OpenSign Papermerge Teedy
Discourse Flarum NodeBB Wallabag FreshRSS Miniflux Linkwarden Karakeep Portainer Coolify CapRover Dokku Infisical Hoppscotch Appwrite Supabase PocketBase
Grist Teable Huginn Frappe-HR Zitadel Tandoor Mealie Paperless-AI Kestra Airbyte Jellyfin Navidrome Element Synapse Mastodon Misskey Hi.Events
OpenMRS Odoo-HR Bitwarden Rustdesk MeshCentral Guacamole Netbox phpIPAM LibreNMS Zabbix Checkmk Graylog Wazuh OpenSearch Typesense Meilisearch""".split()
NAME = lambda s: s.replace('-', ' ') if s not in ('Wiki.js', 'Rocket.Chat', 'Cal.com', 'Hi.Events', 'Easy!Appointments') else s


def volume():
    from google.ads.googleads.client import GoogleAdsClient
    c = GoogleAdsClient.load_from_storage('/home/kojima/work/googleads/google-ads.yaml')
    svc = c.get_service('KeywordPlanIdeaService')
    words = []
    for s in C:
        n = NAME(s); words += [n.lower(), n.lower() + ' 日本語']
    res = {}
    for i in range(0, len(words), 200):
        req = c.get_type('GenerateKeywordHistoricalMetricsRequest')
        req.customer_id = '4966363654'; req.keywords.extend(words[i:i + 200])
        req.language = 'languageConstants/1005'; req.geo_target_constants.append('geoTargetConstants/2392')
        req.keyword_plan_network = c.enums.KeywordPlanNetworkEnum.GOOGLE_SEARCH
        for r in svc.generate_keyword_historical_metrics(request=req).results:
            v = r.keyword_metrics.avg_monthly_searches or 0
            for t in [r.text, *r.close_variants]:
                res[t.lower()] = max(v, res.get(t.lower(), 0))
    out = {s: {'name': NAME(s), 'searches': res.get(NAME(s).lower(), 0), 'searches_ja': res.get(NAME(s).lower() + ' 日本語', 0)} for s in C}
    json.dump(out, open(os.path.join(OUT, 'volume.json'), 'w'), ensure_ascii=False, indent=1)
    for s, v in sorted(out.items(), key=lambda x: -x[1]['searches'])[:60]: print(v['searches'], v['searches_ja'], s)


def qiita(n):
    vol = json.load(open(os.path.join(OUT, 'volume.json')))
    p = os.path.join(OUT, 'qiita.json'); q = json.load(open(p)) if os.path.exists(p) else {}
    todo = [s for s, v in sorted(vol.items(), key=lambda x: -x[1]['searches']) if s not in q][:n]
    for s in todo:
        u = 'https://qiita.com/api/v2/items?per_page=1&query=' + urllib.parse.quote(f'"{vol[s]["name"]}"')
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'kappstore-research'}), timeout=30)
        q[s] = int(r.headers.get('total-count') or 0); left = r.headers.get('rate-remaining')
        json.dump(q, open(p, 'w'), indent=1); print(s, q[s], 'remaining', left)
        if left is not None and int(left) <= 1: break
        time.sleep(1)


def report():
    vol = json.load(open(os.path.join(OUT, 'volume.json'))); q = json.load(open(os.path.join(OUT, 'qiita.json')))
    rows = []
    for s, v in vol.items():
        if s not in q or v['searches'] < 100: continue
        rows.append((round(v['searches'] / (q[s] + 5), 1), s, v['searches'], v['searches_ja'], q[s]))
    rows.sort(reverse=True)
    L = ['| 順 | OSS | 月間検索 | 「日本語」付き | Qiita 記事数 | 検索÷記事 |', '|---|---|---|---|---|---|']
    L += [f'| {i} | {s} | {a:,} | {b:,} | {c:,} | {r} |' for i, (r, s, a, b, c) in enumerate(rows, 1)]
    open(os.path.join(OUT, 'ranking.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:35]))


if __name__ == '__main__':
    {'volume': volume, 'qiita': lambda: qiita(int(sys.argv[2])), 'report': report}[sys.argv[1]]()
