// The modules of the Nuclear Reactors, Materials and Waste Intelligence Atlas, organised into eight navigation groups.
export type Module = { n: number; href: string; title: string; purpose: string; icon: string };
export type NavGroup = { key: string; title: string; blurb: string; modules: Module[] };

export const NAV: NavGroup[] = [
  { key: "explore", title: "Explore", blurb: "Start here: the sector at a glance, on the map and as a network of ideas.", modules: [
    { n: 1, href: "/overview", title: "National Overview", purpose: "Executive dashboard for Sector 14", icon: "LayoutDashboard" },
    { n: 2, href: "/ecosystem", title: "Sector Ecosystem", purpose: "Industries and organisations that make up the sector", icon: "Network" },
    { n: 3, href: "/atlas", title: "Geographic Atlas", purpose: "State-level electricity and workforce statistics", icon: "Map" },
    { n: 4, href: "/graph", title: "Knowledge Graph", purpose: "Interactive semantic relationships", icon: "Share2" },
    { n: 5, href: "/cross-sector", title: "Cross-Sector Dependencies", purpose: "Connections to the other 15 sectors", icon: "Waypoints" },
  ]},
  { key: "energy", title: "Nuclear Energy", blurb: "How civilian reactors make electricity, and the numbers behind it.", modules: [
    { n: 6, href: "/generation", title: "Electricity Generation", purpose: "National and state generation statistics (EIA)", icon: "Zap" },
    { n: 7, href: "/international", title: "International Comparison", purpose: "Nuclear generation and share by country (Ember)", icon: "Globe" },
    { n: 8, href: "/reactors", title: "Reactor Technologies", purpose: "How reactor designs work, from PWRs to fusion", icon: "Atom" },
    { n: 9, href: "/fuel-cycle", title: "Nuclear Fuel Cycle", purpose: "From uranium ore to disposal", icon: "Recycle" },
    { n: 10, href: "/materials", title: "Nuclear Materials", purpose: "Fuels, coolants and structural materials", icon: "Layers" },
    { n: 11, href: "/facilities", title: "Facility Taxonomy", purpose: "Generic profiles of facility types", icon: "Building2" },
    { n: 12, href: "/organizations", title: "Organizations", purpose: "Regulators, laboratories, industry and international bodies", icon: "Landmark" },
    { n: 13, href: "/industries", title: "Industry Classification", purpose: "NAICS codes and what they cover", icon: "Factory" },
    { n: 14, href: "/economy", title: "Workforce and Economy", purpose: "Employment, wages and fleet statistics", icon: "TrendingUp" },
  ]},
  { key: "applications", title: "Applications", blurb: "Radiation and radioactive material in medicine, industry and science.", modules: [
    { n: 15, href: "/medicine", title: "Nuclear Medicine", purpose: "Imaging and therapy with radiopharmaceuticals", icon: "HeartPulse" },
    { n: 16, href: "/industrial", title: "Industrial Applications", purpose: "Radiography, gauging, sterilisation", icon: "Gauge" },
    { n: 17, href: "/science", title: "Scientific Research", purpose: "Research reactors, neutrons and isotopes", icon: "Microscope" },
    { n: 18, href: "/isotopes", title: "Radionuclide Explorer", purpose: "Half-lives, decay and uses", icon: "Radiation" },
  ]},
  { key: "stewardship", title: "Stewardship", blurb: "Waste, the environment and the long-term care of the sector's legacy.", modules: [
    { n: 19, href: "/waste", title: "Radioactive Waste", purpose: "Waste classes and how each is managed", icon: "Archive" },
    { n: 20, href: "/waste-governance", title: "Waste Governance", purpose: "Siting, storage policy and repositories", icon: "Scale" },
    { n: 21, href: "/environment", title: "Environmental Stewardship", purpose: "Emissions, water, land and monitoring", icon: "Leaf" },
    { n: 22, href: "/segments/decommissioning", title: "Decommissioning", purpose: "Retiring facilities safely", icon: "Wrench" },
    { n: 23, href: "/supply-chain", title: "Supply Chains", purpose: "Fuel and isotope value chains", icon: "GitBranch" },
  ]},
  { key: "security", title: "Safety and Security", blurb: "How the sector protects people, the environment and its systems - defensively and educationally.", modules: [
    { n: 24, href: "/technology", title: "Digital and Plant Technology", purpose: "Instrumentation, control and IT", icon: "Cpu" },
    { n: 25, href: "/cyber", title: "Cybersecurity Intelligence", purpose: "Threat categories, explained defensively", icon: "ShieldAlert" },
    { n: 26, href: "/cyber-defense", title: "Cyber Defense Center", purpose: "Defensive controls and governance", icon: "ShieldCheck" },
    { n: 27, href: "/physical-security", title: "Physical Protection", purpose: "Protective security principles", icon: "Lock" },
    { n: 28, href: "/safety", title: "Nuclear Safety", purpose: "Defence in depth and safety principles", icon: "HardHat" },
    { n: 29, href: "/radiation-protection", title: "Radiation Protection", purpose: "Dose, ALARA and everyday radiation", icon: "Biohazard" },
    { n: 30, href: "/incidents", title: "Incident Lessons", purpose: "What official investigations taught", icon: "History" },
    { n: 31, href: "/regulations", title: "Regulatory Intelligence", purpose: "Laws, rules, standards and their status", icon: "Scale" },
    { n: 32, href: "/emergency", title: "Emergency Preparedness", purpose: "Planning zones, alerts and protective actions", icon: "Siren" },
    { n: 33, href: "/resilience", title: "Resilience", purpose: "Grid, fuel, isotope and workforce resilience", icon: "LifeBuoy" },
  ]},
  { key: "research", title: "Research and Simulation", blurb: "Experiment with fictional systems and follow the research.", modules: [
    { n: 34, href: "/simulation", title: "Administrative Simulation Lab", purpose: "Synthetic, fictional simulations", icon: "Activity" },
    { n: 35, href: "/research", title: "Research Intelligence", purpose: "Scholarly works by theme (OpenAlex)", icon: "BookOpen" },
    { n: 36, href: "/emerging-tech", title: "Emerging Technologies", purpose: "Advanced fuels, digital twins, fusion", icon: "Rocket" },
  ]},
  { key: "learn", title: "Learn", blurb: "Courses, quizzes and things to share.", modules: [
    { n: 37, href: "/academy", title: "Learning Academy", purpose: "Interactive courses with quizzes", icon: "GraduationCap" },
    { n: 38, href: "/reports", title: "Reports and Sharing", purpose: "Briefs and shareable collections", icon: "FileText" },
  ]},
  { key: "data", title: "Data and Methodology", blurb: "Where every number comes from, and how it is reviewed.", modules: [
    { n: 39, href: "/data", title: "Data and Methodology", purpose: "Sources, definitions and limitations", icon: "Database" },
  ]},
];

export const EXTRA_LINKS = [
  { href: "/assistant", title: "Nuclear Intelligence Assistant", purpose: "Ask questions answered from Atlas content", icon: "MessagesSquare" },
  { href: "/assessment", title: "Cyber Governance Self-Assessment", purpose: "Private, voluntary organisational self-assessment", icon: "ClipboardCheck" },
];

export const ALL_MODULES: Module[] = NAV.flatMap((g) => g.modules);

export function findModule(pathname: string): { group: NavGroup; module: Module } | null {
  let best: { group: NavGroup; module: Module } | null = null;
  for (const group of NAV) for (const module of group.modules) {
    if (pathname === module.href || pathname.startsWith(module.href + "/")) {
      if (!best || module.href.length > best.module.href.length) best = { group, module };
    }
  }
  return best;
}
