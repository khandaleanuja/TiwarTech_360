import { Button } from "@mui/material";
import ResourcePage from "../components/ResourcePage.jsx";

export default function Services() {
  return (
    <ResourcePage title="Services" url="/services/all" postUrl="/services"
      columns={["id", "name", "description"]}
      fields={[{ name: "name", label: "Name" }, { name: "description", label: "Description" }]}
      actions={(row, send) => (
        <Button onClick={() => send("put", `/services/${row.id}`, { ...row, is_visible: !row.is_visible })}>
          {row.is_visible ? "Hide" : "Show"}
        </Button>
      )} />
  );
}
