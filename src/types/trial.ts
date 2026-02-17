export type OverallStatus =
  | 'RECRUITING'
  | 'NOT_YET_RECRUITING'
  | 'ACTIVE_NOT_RECRUITING'
  | 'ENROLLING_BY_INVITATION'
  | 'COMPLETED'
  | 'TERMINATED'
  | 'WITHDRAWN'
  | 'SUSPENDED'
  | 'UNKNOWN'
  | 'AVAILABLE'
  | 'NO_LONGER_AVAILABLE'
  | 'TEMPORARILY_NOT_AVAILABLE'
  | 'APPROVED_FOR_MARKETING'
  | 'WITHHELD'

export type StudyType = 'INTERVENTIONAL' | 'OBSERVATIONAL' | 'EXPANDED_ACCESS'

export type Phase =
  | 'PHASE1'
  | 'PHASE2'
  | 'PHASE3'
  | 'PHASE4'
  | 'EARLY_PHASE1'
  | 'NA'

interface DateStruct {
  date: string
  type?: 'ACTUAL' | 'ESTIMATED'
}

interface Organization {
  fullName: string
  class: string
}

interface IdentificationModule {
  nctId: string
  briefTitle: string
  officialTitle?: string
  acronym?: string
  organization: Organization
}

interface ExpandedAccessInfo {
  hasExpandedAccess: boolean
  nctId?: string
}

interface StatusModule {
  overallStatus: OverallStatus
  expandedAccessInfo?: ExpandedAccessInfo
  startDateStruct?: DateStruct
  studyFirstSubmitDate?: string
}

interface ResponsibleParty {
  type: string
  investigatorAffiliation?: string
  investigatorFullName?: string
  investigatorTitle?: string
}

interface Sponsor {
  name: string
  class: string
}

interface SponsorCollaboratorsModule {
  responsibleParty: ResponsibleParty
  leadSponsor: Sponsor
}

interface DescriptionModule {
  briefSummary?: string
}

interface ConditionsModule {
  conditions: string[]
  keywords?: string[]
}

interface EnrollmentInfo {
  count: number
  type: 'ACTUAL' | 'ESTIMATED'
}

interface DesignModule {
  studyType: StudyType
  phases?: Phase[]
  enrollmentInfo?: EnrollmentInfo
}

interface EligibilityModule {
  eligibilityCriteria?: string
  minimumAge?: string
  maximumAge?: string
}

interface Contact {
  name?: string
  role?: string
  phone?: string
  email?: string
}

interface Location {
  status?: OverallStatus
  state?: string
  country?: string
  contacts?: Contact[]
}

interface ContactsLocationsModule {
  centralContacts?: Contact[]
  locations?: Location[]
}

interface ProtocolSection {
  identificationModule: IdentificationModule
  statusModule: StatusModule
  sponsorCollaboratorsModule: SponsorCollaboratorsModule
  descriptionModule?: DescriptionModule
  conditionsModule?: ConditionsModule
  designModule: DesignModule
  eligibilityModule: EligibilityModule
  contactsLocationsModule?: ContactsLocationsModule
}

export interface Study {
  protocolSection: ProtocolSection
  derivedSection?: {
    conditionBrowseModule?: {
      meshes?: Array<{ id: string; term: string }>
    }
  }
}

export interface ApiResponse {
  studies: Study[]
  nextPageToken?: string
  totalCount?: number
}

export type PhaseFilter = 'PHASE1' | 'PHASE2' | 'PHASE3'
export type StudyTypeFilter = 'any' | 'INTERVENTIONAL' | 'OBSERVATIONAL'
export type TumorTypeFilter = 'any' | 'LUNG' | 'BREAST' | 'MELANOMA' | 'GBM' | 'OTHER_SOLID'

export interface SearchParams {
  age: number | null
  studyType: StudyTypeFilter
  phases: PhaseFilter[]
  country: string | null
  continent: string | null
  statuses: OverallStatus[]
  tumorType: TumorTypeFilter
}

export type FilterResult =
  | { include: true }
  | { include: false; reason: string }
