import {
  Activity, Archive, Atom, BarChart3, Biohazard, BookOpen, Building2, ClipboardCheck, Cpu, Database, Factory, FileText, Gauge, GitBranch, Globe,
  GraduationCap, HardHat, HeartPulse, History, Landmark, Layers, LayoutDashboard, Leaf, LifeBuoy, Lock, Map, MessagesSquare, Microscope, Network,
  Radiation, Recycle, Rocket, Scale, Share2, ShieldAlert, ShieldCheck, Siren, TrendingUp, Waypoints, Wrench, Zap, Circle, type LucideIcon,
} from "lucide-react";

const ICONS: Record<string, LucideIcon> = {
  Activity, Archive, Atom, BarChart3, Biohazard, BookOpen, Building2, ClipboardCheck, Cpu, Database, Factory, FileText, Gauge, GitBranch, Globe,
  GraduationCap, HardHat, HeartPulse, History, Landmark, Layers, LayoutDashboard, Leaf, LifeBuoy, Lock, Map, MessagesSquare, Microscope, Network,
  Radiation, Recycle, Rocket, Scale, Share2, ShieldAlert, ShieldCheck, Siren, TrendingUp, Waypoints, Wrench, Zap,
};

export function Icon({ name, size = 16, className }: { name: string; size?: number; className?: string }) {
  const C = ICONS[name] ?? Circle;
  return <C size={size} className={className} aria-hidden />;
}
