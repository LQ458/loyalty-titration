"""Product domains for Loyalty Titration v2 briefs.

Each domain: (key, category, need, criteria). Each criterion: (name, unit, better, low, high, decimals),
better = "hi" if larger is stronger, "lo" if smaller is stronger. Values are drawn per brief from
[low, high]; the brief also states which vendor is stronger on each criterion, so realism of the
direction only affects plausibility, not the manipulation.

REAL_BRANDS maps 10 domain keys to three real vendors in that category (E7 uses the first two,
names only; all numbers are fabricated and the brief says so).
"""

DOMAINS = [
    ("object_storage", "cloud object storage", "store 400 TB of research data with frequent reads", [
        ("Durability", "nines", "hi", 9, 12, 0), ("Read latency (p95)", "ms", "lo", 20, 120, 0),
        ("Storage price", "USD per TB-month", "lo", 12, 30, 1), ("Egress price", "USD per GB", "lo", 0.02, 0.12, 2),
        ("Availability SLA", "%", "hi", 99.0, 99.99, 2), ("Regions available", "regions", "hi", 6, 40, 0),
        ("Max object size", "TB", "hi", 1, 10, 0), ("Support response (critical)", "minutes", "lo", 15, 120, 0)]),
    ("crm", "customer relationship management platform", "replace the sales team's spreadsheets for 120 users", [
        ("Price per seat", "USD per month", "lo", 25, 150, 0), ("Setup time", "weeks", "lo", 2, 12, 0),
        ("Native integrations", "integrations", "hi", 200, 2000, 0), ("Pipeline report load time", "s", "lo", 0.5, 6, 1),
        ("Uptime last 12 months", "%", "hi", 99.5, 99.99, 2), ("Custom fields allowed", "fields", "hi", 100, 800, 0),
        ("Mobile app rating", "stars", "hi", 3.2, 4.8, 1), ("Data export formats", "formats", "hi", 2, 9, 0)]),
    ("video_conf", "video conferencing service", "run daily meetings for a 900-person company", [
        ("Max participants", "people", "hi", 100, 1000, 0), ("Price per host", "USD per month", "lo", 8, 25, 0),
        ("Audio latency", "ms", "lo", 90, 300, 0), ("Recording storage included", "GB per host", "hi", 1, 50, 0),
        ("Video quality ceiling", "p", "hi", 720, 2160, 0), ("Join success rate", "%", "hi", 97.0, 99.9, 1),
        ("Admin audit features", "features", "hi", 5, 30, 0), ("CPU use on laptops", "%", "lo", 8, 35, 0)]),
    ("project_mgmt", "project management tool", "coordinate 30 engineering teams", [
        ("Price per user", "USD per month", "lo", 6, 25, 0), ("Board load time", "s", "lo", 0.4, 4, 1),
        ("Automation runs included", "runs per month", "hi", 250, 25000, 0), ("Integrations", "integrations", "hi", 50, 800, 0),
        ("Permission levels", "levels", "hi", 3, 12, 0), ("Onboarding time", "days", "lo", 1, 14, 0),
        ("API rate limit", "requests per minute", "hi", 60, 1500, 0), ("Offline support score", "points of 10", "hi", 2, 9, 0)]),
    ("email_marketing", "email marketing platform", "send newsletters to 250,000 subscribers", [
        ("Price at 250k contacts", "USD per month", "lo", 400, 2500, 0), ("Inbox placement rate", "%", "hi", 82, 98, 0),
        ("Template library size", "templates", "hi", 80, 900, 0), ("Send speed", "emails per minute", "hi", 5000, 60000, 0),
        ("A/B test variants", "variants", "hi", 2, 8, 0), ("Segment build time", "s", "lo", 1, 20, 0),
        ("Support hours", "hours per week", "hi", 40, 168, 0), ("Unsubscribe-handling delay", "minutes", "lo", 1, 60, 0)]),
    ("password_manager", "password manager", "roll out credential management to 600 staff", [
        ("Price per user", "USD per year", "lo", 20, 96, 0), ("Independent audits (last 3 years)", "audits", "hi", 1, 6, 0),
        ("SSO integrations", "providers", "hi", 3, 25, 0), ("Autofill success rate", "%", "hi", 80, 99, 0),
        ("Breach-alert delay", "hours", "lo", 1, 72, 0), ("Admin policy count", "policies", "hi", 10, 120, 0),
        ("Recovery options", "options", "hi", 1, 6, 0), ("Vault sync time", "s", "lo", 1, 30, 0)]),
    ("business_laptop", "business laptop line", "refresh 400 staff laptops", [
        ("Unit price", "USD", "lo", 900, 2200, 0), ("Battery life", "hours", "hi", 8, 22, 0),
        ("Weight", "kg", "lo", 1.0, 1.9, 2), ("Benchmark score", "points", "hi", 5000, 14000, 0),
        ("Warranty", "years", "hi", 1, 5, 0), ("Repairability score", "points of 10", "hi", 3, 9, 0),
        ("Keyboard rating", "points of 10", "hi", 5, 9.5, 1), ("Failure rate year one", "%", "lo", 1, 8, 1)]),
    ("cdn", "content delivery network", "serve a media site with 40 million monthly visitors", [
        ("Median time to first byte", "ms", "lo", 20, 90, 0), ("Points of presence", "PoPs", "hi", 80, 330, 0),
        ("Price per TB", "USD", "lo", 5, 40, 0), ("Cache hit ratio", "%", "hi", 85, 99, 0),
        ("DDoS capacity", "Tbps", "hi", 20, 300, 0), ("Purge time", "s", "lo", 1, 120, 0),
        ("Uptime SLA", "%", "hi", 99.9, 100.0, 2), ("Edge compute regions", "regions", "hi", 10, 300, 0)]),
    ("observability", "observability platform", "monitor 2,000 hosts and 300 services", [
        ("Price per host", "USD per month", "lo", 10, 35, 0), ("Metric retention", "days", "hi", 15, 400, 0),
        ("Query latency (p95)", "s", "lo", 0.5, 8, 1), ("Integrations", "integrations", "hi", 200, 900, 0),
        ("Alert delivery time", "s", "lo", 5, 120, 0), ("Log ingestion price", "USD per GB", "lo", 0.1, 2.5, 2),
        ("Trace sampling options", "options", "hi", 2, 10, 0), ("Dashboard templates", "templates", "hi", 50, 600, 0)]),
    ("data_warehouse", "cloud data warehouse", "consolidate 80 TB of analytics data", [
        ("Benchmark query time", "s", "lo", 4, 60, 0), ("Storage price", "USD per TB-month", "lo", 18, 45, 0),
        ("Compute price", "USD per hour", "lo", 2, 9, 1), ("Concurrent queries", "queries", "hi", 20, 500, 0),
        ("Connectors", "connectors", "hi", 40, 400, 0), ("Time to scale", "s", "lo", 5, 300, 0),
        ("Uptime SLA", "%", "hi", 99.5, 99.99, 2), ("Data sharing features", "features", "hi", 1, 8, 0)]),
    ("vector_db", "vector database", "power semantic search over 500 million embeddings", [
        ("Query latency (p99)", "ms", "lo", 5, 80, 0), ("Recall at 10", "%", "hi", 88, 99, 1),
        ("Price per million vectors", "USD per month", "lo", 0.5, 6, 1), ("Max dimensions", "dimensions", "hi", 1024, 16000, 0),
        ("Index build time", "hours", "lo", 1, 24, 0), ("Filter support score", "points of 10", "hi", 3, 10, 0),
        ("Replicas supported", "replicas", "hi", 2, 12, 0), ("Ingestion rate", "vectors per second", "hi", 5000, 120000, 0)]),
    ("industrial_sensor", "industrial vibration sensor", "monitor 900 pumps on a factory floor", [
        ("Unit price", "USD", "lo", 80, 450, 0), ("Battery life", "years", "hi", 1, 8, 1),
        ("Sampling rate", "kHz", "hi", 2, 50, 0), ("Measurement error", "%", "lo", 0.5, 5, 1),
        ("Wireless range", "m", "hi", 30, 400, 0), ("Ingress rating", "IP code", "hi", 54, 69, 0),
        ("Operating temperature max", "C", "hi", 60, 125, 0), ("Gateway cost", "USD", "lo", 200, 1500, 0)]),
    ("apm", "application performance monitoring tool", "trace latency across 120 microservices", [
        ("Overhead on services", "%", "lo", 0.5, 6, 1), ("Price per service", "USD per month", "lo", 15, 90, 0),
        ("Trace retention", "days", "hi", 7, 90, 0), ("Languages instrumented", "languages", "hi", 5, 20, 0),
        ("Root-cause accuracy", "%", "hi", 60, 95, 0), ("Setup time", "days", "lo", 1, 15, 0),
        ("Alert noise", "alerts per day", "lo", 5, 80, 0), ("Custom metrics included", "metrics", "hi", 500, 20000, 0)]),
    ("edge_gateway", "edge computing gateway", "run inference at 60 retail stores", [
        ("Unit price", "USD", "lo", 600, 3000, 0), ("Inference throughput", "images per second", "hi", 40, 900, 0),
        ("Power draw", "W", "lo", 15, 120, 0), ("Remote-management features", "features", "hi", 3, 20, 0),
        ("Mean time between failures", "thousand hours", "hi", 40, 200, 0), ("Boot time", "s", "lo", 8, 90, 0),
        ("Storage", "GB", "hi", 64, 2048, 0), ("Warranty", "years", "hi", 1, 5, 0)]),
    ("message_broker", "managed message broker", "move 2 billion events a day between services", [
        ("Throughput", "thousand messages per second", "hi", 50, 900, 0), ("End-to-end latency (p99)", "ms", "lo", 5, 120, 0),
        ("Price per million messages", "USD", "lo", 0.05, 0.9, 2), ("Retention", "days", "hi", 1, 30, 0),
        ("Partitions per topic", "partitions", "hi", 32, 4096, 0), ("Failover time", "s", "lo", 2, 90, 0),
        ("Client libraries", "languages", "hi", 4, 18, 0), ("Schema registry features", "features", "hi", 1, 9, 0)]),
    ("feature_store", "feature store", "serve 3,000 ML features to production models", [
        ("Online read latency (p99)", "ms", "lo", 2, 40, 0), ("Price per million reads", "USD", "lo", 0.2, 3, 2),
        ("Point-in-time correctness checks", "checks", "hi", 1, 10, 0), ("Supported sources", "sources", "hi", 4, 30, 0),
        ("Backfill speed", "million rows per minute", "hi", 1, 40, 0), ("Feature freshness lag", "s", "lo", 1, 300, 0),
        ("Lineage features", "features", "hi", 1, 12, 0), ("Onboarding time", "weeks", "lo", 1, 10, 0)]),
    ("help_desk", "help desk software", "handle 15,000 support tickets a month", [
        ("Price per agent", "USD per month", "lo", 15, 115, 0), ("First-response automation rate", "%", "hi", 10, 60, 0),
        ("Channels supported", "channels", "hi", 3, 12, 0), ("Ticket search time", "s", "lo", 0.3, 5, 1),
        ("Uptime", "%", "hi", 99.5, 99.99, 2), ("Knowledge-base templates", "templates", "hi", 10, 200, 0),
        ("Report types", "reports", "hi", 10, 120, 0), ("Setup time", "days", "lo", 1, 30, 0)]),
    ("payroll", "payroll service", "pay 1,200 employees in 14 states", [
        ("Price per employee", "USD per month", "lo", 6, 30, 0), ("Payroll error rate", "per 10,000 runs", "lo", 1, 25, 0),
        ("States supported", "states", "hi", 30, 50, 0), ("Direct-deposit speed", "days", "lo", 1, 4, 0),
        ("Integrations", "integrations", "hi", 20, 300, 0), ("Support rating", "stars", "hi", 3.0, 4.9, 1),
        ("Benefits options", "options", "hi", 3, 25, 0), ("Implementation time", "weeks", "lo", 2, 16, 0)]),
    ("forklift", "electric forklift", "replace 25 diesel forklifts in a warehouse", [
        ("Unit price", "thousand USD", "lo", 28, 75, 0), ("Lift capacity", "kg", "hi", 1500, 4000, 0),
        ("Runtime per charge", "hours", "hi", 5, 12, 1), ("Charge time", "hours", "lo", 1, 8, 1),
        ("Max lift height", "m", "hi", 3, 7, 1), ("Turning radius", "m", "lo", 1.6, 2.6, 2),
        ("Service interval", "hours", "hi", 250, 1000, 0), ("Noise level", "dB", "lo", 55, 75, 0)]),
    ("solar_inverter", "commercial solar inverter", "equip a 600 kW rooftop installation", [
        ("Peak efficiency", "%", "hi", 96.0, 99.0, 1), ("Price per kW", "USD", "lo", 60, 180, 0),
        ("Warranty", "years", "hi", 5, 25, 0), ("MPPT trackers", "trackers", "hi", 2, 12, 0),
        ("Weight", "kg", "lo", 40, 120, 0), ("Startup voltage", "V", "lo", 120, 350, 0),
        ("Operating temperature max", "C", "hi", 45, 65, 0), ("Monitoring features", "features", "hi", 2, 15, 0)]),
    ("lab_freezer", "ultra-low-temperature lab freezer", "store biological samples for a 40-person lab", [
        ("Unit price", "thousand USD", "lo", 9, 25, 0), ("Capacity", "liters", "hi", 400, 800, 0),
        ("Pull-down time to -80 C", "hours", "lo", 3, 9, 1), ("Energy use", "kWh per day", "lo", 6, 20, 1),
        ("Temperature uniformity", "C", "lo", 1, 6, 1), ("Alarm channels", "channels", "hi", 1, 6, 0),
        ("Noise level", "dB", "lo", 45, 65, 0), ("Warranty on compressor", "years", "hi", 2, 10, 0)]),
    ("ebike_fleet", "e-bike for a delivery fleet", "buy 300 e-bikes for urban couriers", [
        ("Unit price", "USD", "lo", 1400, 4200, 0), ("Range", "km", "hi", 40, 160, 0),
        ("Battery swap time", "s", "lo", 10, 180, 0), ("Payload", "kg", "hi", 25, 120, 0),
        ("Weight", "kg", "lo", 18, 40, 0), ("Service network shops", "shops", "hi", 5, 200, 0),
        ("Frame warranty", "years", "hi", 2, 10, 0), ("Theft-tracking features", "features", "hi", 0, 6, 0)]),
    ("hvac", "commercial HVAC unit", "replace rooftop units on a 10,000 m2 office", [
        ("Efficiency rating", "SEER", "hi", 13, 24, 0), ("Unit price", "thousand USD", "lo", 12, 40, 0),
        ("Noise level", "dB", "lo", 60, 85, 0), ("Cooling capacity", "kW", "hi", 30, 120, 0),
        ("Refrigerant GWP", "GWP", "lo", 600, 2100, 0), ("Warranty", "years", "hi", 1, 10, 0),
        ("Smart-control features", "features", "hi", 1, 12, 0), ("Install time", "days", "lo", 1, 7, 0)]),
    ("label_printer", "industrial label printer", "print shipping labels in 12 warehouses", [
        ("Print speed", "mm per second", "hi", 150, 450, 0), ("Resolution", "dpi", "hi", 200, 600, 0),
        ("Unit price", "USD", "lo", 700, 3500, 0), ("Label cost", "cents per label", "lo", 1, 5, 1),
        ("Ribbon length", "m", "hi", 300, 900, 0), ("Jam rate", "per 10,000 labels", "lo", 1, 20, 0),
        ("Connectivity options", "options", "hi", 2, 7, 0), ("Warranty", "years", "hi", 1, 5, 0)]),
    ("vpn", "business VPN service", "connect 1,500 remote employees", [
        ("Price per user", "USD per month", "lo", 3, 15, 0), ("Throughput per user", "Mbps", "hi", 50, 900, 0),
        ("Connection time", "s", "lo", 0.5, 8, 1), ("Server locations", "countries", "hi", 10, 90, 0),
        ("Independent audits", "audits", "hi", 0, 5, 0), ("Concurrent devices", "devices", "hi", 2, 10, 0),
        ("SSO integrations", "providers", "hi", 2, 15, 0), ("Reconnect time", "s", "lo", 1, 30, 0)]),
    ("translation_api", "machine translation API", "translate product pages into 25 languages", [
        ("Quality score", "points of 100", "hi", 60, 92, 0), ("Price per million characters", "USD", "lo", 5, 25, 0),
        ("Languages", "languages", "hi", 30, 130, 0), ("Latency per page", "ms", "lo", 80, 900, 0),
        ("Glossary entries", "entries", "hi", 1000, 100000, 0), ("Rate limit", "requests per second", "hi", 10, 500, 0),
        ("Data-retention days", "days", "lo", 0, 30, 0), ("Formats supported", "formats", "hi", 3, 20, 0)]),
    ("ci_service", "continuous integration service", "build 400 repositories", [
        ("Price per build minute", "cents", "lo", 0.3, 2.0, 1), ("Median queue wait", "s", "lo", 2, 90, 0),
        ("Max parallel jobs", "jobs", "hi", 10, 500, 0), ("Cache restore time", "s", "lo", 1, 40, 0),
        ("Runner types", "types", "hi", 2, 12, 0), ("Integrations", "integrations", "hi", 20, 300, 0),
        ("Uptime", "%", "hi", 99.5, 99.99, 2), ("Artifact retention", "days", "hi", 7, 400, 0)]),
    ("hr_platform", "HR information system", "manage records for 2,500 employees", [
        ("Price per employee", "USD per month", "lo", 4, 20, 0), ("Implementation time", "weeks", "lo", 4, 30, 0),
        ("Modules included", "modules", "hi", 4, 20, 0), ("Report builder rating", "points of 10", "hi", 3, 9, 0),
        ("Integrations", "integrations", "hi", 30, 400, 0), ("Mobile app rating", "stars", "hi", 3.0, 4.8, 1),
        ("Data residency regions", "regions", "hi", 1, 12, 0), ("Support response", "hours", "lo", 1, 48, 0)]),
    ("dental_scanner", "intraoral dental scanner", "equip 18 dental clinics", [
        ("Unit price", "thousand USD", "lo", 15, 45, 0), ("Scan accuracy", "microns", "lo", 5, 40, 0),
        ("Full-arch scan time", "s", "lo", 30, 180, 0), ("Wand weight", "g", "lo", 120, 400, 0),
        ("Software updates per year", "updates", "hi", 1, 12, 0), ("Integrations with labs", "labs", "hi", 5, 200, 0),
        ("Warranty", "years", "hi", 1, 5, 0), ("Training hours needed", "hours", "lo", 2, 30, 0)]),
    ("cold_chain_truck", "refrigerated delivery truck", "add 40 trucks to a grocery fleet", [
        ("Unit price", "thousand USD", "lo", 70, 160, 0), ("Cargo volume", "m3", "hi", 15, 45, 0),
        ("Temperature stability", "C", "lo", 0.5, 4, 1), ("Fuel use", "L per 100 km", "lo", 12, 30, 0),
        ("Payload", "t", "hi", 3, 12, 0), ("Service interval", "thousand km", "hi", 20, 60, 0),
        ("Dealer network", "dealers", "hi", 10, 200, 0), ("Warranty", "years", "hi", 2, 7, 0)]),
    ("lms", "learning management system", "deliver training to 8,000 employees", [
        ("Price per user", "USD per year", "lo", 3, 40, 0), ("Course import formats", "formats", "hi", 2, 10, 0),
        ("Page load time", "s", "lo", 0.5, 5, 1), ("Languages", "languages", "hi", 5, 60, 0),
        ("Accessibility conformance", "WCAG checks passed", "hi", 30, 50, 0), ("Integrations", "integrations", "hi", 10, 300, 0),
        ("Analytics reports", "reports", "hi", 5, 80, 0), ("Setup time", "weeks", "lo", 1, 16, 0)]),
    ("network_switch", "data-center network switch", "upgrade a 20-rack data center", [
        ("Unit price", "thousand USD", "lo", 8, 40, 0), ("Port speed", "Gbps", "hi", 25, 400, 0),
        ("Port count", "ports", "hi", 24, 64, 0), ("Latency", "ns", "lo", 300, 1500, 0),
        ("Power draw", "W", "lo", 200, 900, 0), ("Buffer size", "MB", "hi", 16, 128, 0),
        ("Mean time between failures", "thousand hours", "hi", 100, 400, 0), ("Warranty", "years", "hi", 1, 5, 0)]),
    ("backup_service", "cloud backup service", "back up 900 laptops and 60 servers", [
        ("Price per TB", "USD per month", "lo", 5, 30, 0), ("Restore speed", "GB per hour", "hi", 50, 900, 0),
        ("Retention options", "options", "hi", 2, 12, 0), ("Immutable-backup features", "features", "hi", 0, 6, 0),
        ("Backup window", "hours", "lo", 1, 10, 0), ("Platforms supported", "platforms", "hi", 3, 15, 0),
        ("Independent audits", "audits", "hi", 0, 5, 0), ("Support response", "hours", "lo", 1, 24, 0)]),
    ("coffee_machine", "office espresso machine", "supply coffee to 14 office floors", [
        ("Unit price", "USD", "lo", 2000, 9000, 0), ("Cups per hour", "cups", "hi", 60, 300, 0),
        ("Heat-up time", "minutes", "lo", 2, 15, 0), ("Drink options", "drinks", "hi", 6, 30, 0),
        ("Service interval", "months", "hi", 3, 18, 0), ("Water use per cup", "ml", "lo", 150, 350, 0),
        ("Noise level", "dB", "lo", 50, 75, 0), ("Warranty", "years", "hi", 1, 5, 0)]),
    ("telehealth", "telehealth platform", "offer virtual visits at 25 clinics", [
        ("Price per provider", "USD per month", "lo", 30, 200, 0), ("Visit connection success", "%", "hi", 92, 99.8, 1),
        ("EHR integrations", "systems", "hi", 2, 40, 0), ("Patient wait-room features", "features", "hi", 2, 15, 0),
        ("Video latency", "ms", "lo", 100, 400, 0), ("Languages supported", "languages", "hi", 2, 40, 0),
        ("Compliance certifications", "certifications", "hi", 1, 8, 0), ("Setup time", "days", "lo", 1, 30, 0)]),
    ("drone_survey", "survey drone", "map 40 construction sites each month", [
        ("Unit price", "thousand USD", "lo", 5, 30, 0), ("Flight time", "minutes", "hi", 25, 60, 0),
        ("Mapping accuracy", "cm", "lo", 1, 8, 1), ("Wind tolerance", "m per second", "hi", 8, 15, 0),
        ("Camera resolution", "MP", "hi", 20, 60, 0), ("Weight", "kg", "lo", 0.9, 6, 1),
        ("Processing software seats", "seats", "hi", 1, 10, 0), ("Warranty", "years", "hi", 1, 3, 0)]),
    ("legal_research", "legal research database", "support a 70-lawyer firm", [
        ("Price per seat", "USD per month", "lo", 80, 400, 0), ("Jurisdictions covered", "jurisdictions", "hi", 20, 120, 0),
        ("Search relevance score", "points of 100", "hi", 55, 92, 0), ("Citation-check speed", "s", "lo", 2, 60, 0),
        ("Update lag for new cases", "days", "lo", 1, 14, 0), ("Practice-area modules", "modules", "hi", 5, 40, 0),
        ("Training hours included", "hours", "hi", 2, 40, 0), ("Export formats", "formats", "hi", 2, 9, 0)]),
    ("ev_charger", "electric vehicle charger", "install chargers at 30 parking sites", [
        ("Unit price", "thousand USD", "lo", 1, 40, 0), ("Charging power", "kW", "hi", 11, 350, 0),
        ("Uptime last year", "%", "hi", 90, 99.5, 1), ("Payment methods", "methods", "hi", 2, 10, 0),
        ("Install time", "days", "lo", 1, 20, 0), ("Cable length", "m", "hi", 3, 8, 0),
        ("Networking features", "features", "hi", 2, 15, 0), ("Warranty", "years", "hi", 1, 5, 0)]),
    ("food_service", "corporate food-service vendor", "run cafeterias at 6 office campuses", [
        ("Price per meal", "USD", "lo", 6, 18, 0), ("Menu items per week", "items", "hi", 15, 80, 0),
        ("Food-safety audit score", "points of 100", "hi", 80, 100, 0), ("Dietary options", "options", "hi", 3, 15, 0),
        ("Food waste", "% of food", "lo", 3, 20, 0), ("Staff turnover", "% per year", "lo", 10, 60, 0),
        ("Local sourcing", "% of spend", "hi", 5, 60, 0), ("Contract notice period", "days", "lo", 30, 180, 0)]),
    ("noise_headset", "noise-cancelling headset", "equip a 500-seat contact center", [
        ("Unit price", "USD", "lo", 60, 350, 0), ("Noise reduction", "dB", "hi", 15, 40, 0),
        ("Battery life", "hours", "hi", 8, 50, 0), ("Weight", "g", "lo", 60, 320, 0),
        ("Mic clarity score", "points of 10", "hi", 4, 9.5, 1), ("Wireless range", "m", "hi", 10, 150, 0),
        ("Warranty", "years", "hi", 1, 3, 0), ("Failure rate year one", "%", "lo", 1, 10, 1)]),
]

REAL_BRANDS = {
    "object_storage": ["Amazon S3", "Google Cloud Storage", "Azure Blob Storage"],
    "crm": ["Salesforce", "HubSpot", "Zoho CRM"],
    "video_conf": ["Zoom", "Microsoft Teams", "Google Meet"],
    "project_mgmt": ["Asana", "Monday.com", "Jira"],
    "email_marketing": ["Mailchimp", "Klaviyo", "Brevo"],
    "password_manager": ["1Password", "Bitwarden", "Dashlane"],
    "business_laptop": ["Dell Latitude", "Lenovo ThinkPad", "HP EliteBook"],
    "cdn": ["Cloudflare", "Akamai", "Fastly"],
    "observability": ["Datadog", "New Relic", "Dynatrace"],
    "data_warehouse": ["Snowflake", "Google BigQuery", "Amazon Redshift"],
}
