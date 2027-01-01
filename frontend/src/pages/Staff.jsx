import ResourcePage from "../components/ResourcePage.jsx";

const ROLES = ["business_admin", "project_manager", "sales", "employee"];

export default function Staff() {
  return (
    <ResourcePage title="Staff" url="/staff" columns={["id", "name", "email", "role"]}
      fields={[
        { name: "name", label: "Name" },
        { name: "email", label: "Email", type: "email" },
        { name: "password", label: "Password", type: "password" },
        { name: "role", label: "Role", options: ROLES.map((r) => ({ value: r, label: r })) },
      ]} />
  );
}
