const ADMINS = ["super_admin", "business_admin"];

// Which role sees which page
export const MENU = [
  { path: "/", label: "Dashboard", roles: ADMINS },
  { path: "/clients", label: "Clients", roles: ADMINS },
  { path: "/services", label: "Services", roles: ["super_admin"] },
  { path: "/enquiries", label: "Enquiries", roles: [...ADMINS, "sales", "client"] },
  { path: "/leads", label: "Leads", roles: [...ADMINS, "sales"] },
  { path: "/quotations", label: "Quotations", roles: [...ADMINS, "sales", "client"] },
  { path: "/projects", label: "Projects", roles: [...ADMINS, "project_manager", "client"] },
  { path: "/tasks", label: "Tasks", roles: [...ADMINS, "project_manager", "employee"] },
  { path: "/tickets", label: "Tickets", roles: [...ADMINS, "employee", "client"] },
  { path: "/invoices", label: "Invoices", roles: [...ADMINS, "client"] },
];
