import { Button } from "@mui/material";
import api from "../api.js";
import ResourcePage, { Choice } from "../components/ResourcePage.jsx";

async function showProgress(id) {
  const { data } = await api.get(`/projects/${id}/milestones`);
  const lines = data.map((m) => `#${m.id} ${m.title}: ${m.done_tasks}/${m.total_tasks} tasks done`);
  window.alert(lines.join("\n") || "No milestones yet");
}

export default function Projects() {
  const isClient = localStorage.getItem("role") === "client";

  return (
    <ResourcePage title="Projects" url="/projects"
      columns={["id", "name", "status"]}
      actions={(row, send) => (
        <>
          <Button onClick={() => showProgress(row.id)}>Milestones</Button>
          {!isClient && (
            <>
              <Button onClick={() => {
                const title = window.prompt("Milestone title");
                if (title) send("post", `/projects/${row.id}/milestones`, { title });
              }}>Add milestone</Button>
              <Choice value={row.status} options={["planned", "active", "completed"]}
                onChange={(status) => send("put", `/projects/${row.id}/status`, { status })} />
            </>
          )}
        </>
      )} />
  );
}
