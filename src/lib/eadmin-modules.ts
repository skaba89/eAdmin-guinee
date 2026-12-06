import type { AppPage } from '@/store/app-store'

export type ModuleStatus = 'available' | 'partial' | 'planned'
export interface EAdminModule {
  readonly id: string
  readonly name: string
  readonly description: string
  readonly status: ModuleStatus
  readonly pages: readonly AppPage[]
}

// Presentation metadata only. Never use this registry to grant permissions.
export const EADMIN_MODULES = [
  {
    "id": "administration",
    "name": "eAdmin Administration",
    "description": "Courriers, circuits de validation et administration des institutions.",
    "status": "available",
    "pages": [
      "admin",
      "courriers",
      "workflow"
    ]
  },
  {
    "id": "citoyen",
    "name": "eAdmin Citoyen",
    "description": "Portail citoyen et suivi des demandes administratives.",
    "status": "available",
    "pages": [
      "citizen-portal",
      "public-citizen-portal",
      "service-requests"
    ]
  },
  {
    "id": "commune",
    "name": "eAdmin Commune",
    "description": "Espace mairie et traitement des demandes locales.",
    "status": "available",
    "pages": [
      "mairie-dashboard"
    ]
  },
  {
    "id": "etat-civil",
    "name": "eAdmin État Civil",
    "description": "Gestion des actes et registres ; qualification métier à compléter.",
    "status": "partial",
    "pages": [
      "birth-certificate-db"
    ]
  },
  {
    "id": "ged",
    "name": "eAdmin GED",
    "description": "Gestion électronique des documents et recherche.",
    "status": "available",
    "pages": [
      "ged"
    ]
  },
  {
    "id": "signature",
    "name": "eAdmin Signature",
    "description": "Parapheur et circuits de confiance ; qualification juridique externe requise.",
    "status": "partial",
    "pages": [
      "signatures"
    ]
  },
  {
    "id": "finance",
    "name": "eAdmin Finance",
    "description": "Finances publiques et pilotage budgétaire.",
    "status": "planned",
    "pages": []
  },
  {
    "id": "paiement",
    "name": "eAdmin Paiement",
    "description": "Paiements et recettes administratives.",
    "status": "planned",
    "pages": []
  },
  {
    "id": "identite",
    "name": "eAdmin Identité",
    "description": "Gestion des comptes, habilitations et fédération ; identité nationale à qualifier.",
    "status": "partial",
    "pages": [
      "users",
      "agence-dashboard"
    ]
  },
  {
    "id": "ia",
    "name": "eAdmin IA",
    "description": "Assistance et analyse documentaire avec validation humaine.",
    "status": "partial",
    "pages": [
      "ai-assistant"
    ]
  },
  {
    "id": "analytics",
    "name": "eAdmin Analytics",
    "description": "Indicateurs et tableaux de bord administratifs.",
    "status": "partial",
    "pages": [
      "analytics"
    ]
  },
  {
    "id": "gis",
    "name": "eAdmin GIS",
    "description": "Cartographie territoriale et services géographiques.",
    "status": "planned",
    "pages": []
  },
  {
    "id": "connect",
    "name": "eAdmin Connect",
    "description": "Interopérabilité et intégrations gouvernementales à qualifier.",
    "status": "partial",
    "pages": []
  },
  {
    "id": "rendez-vous",
    "name": "eAdmin Rendez-vous",
    "description": "Planification des rendez-vous administratifs.",
    "status": "planned",
    "pages": []
  },
  {
    "id": "opendata",
    "name": "eAdmin OpenData",
    "description": "Publication gouvernée de données publiques.",
    "status": "planned",
    "pages": []
  }
] as const satisfies readonly EAdminModule[]

export const MODULE_STATUS_LABELS: Record<ModuleStatus, string> = {
  available: 'Fonctionnalités existantes',
  partial: 'En qualification',
  planned: 'À venir',
}

export function moduleForPage(page: AppPage): EAdminModule | undefined {
  return (EADMIN_MODULES as readonly EAdminModule[]).find(module => module.pages.includes(page))
}
