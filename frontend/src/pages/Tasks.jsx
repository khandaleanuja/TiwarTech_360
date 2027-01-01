import ResourcePage, { Choice } from "../components/ResourcePage.jsx";
import useOptions from "../useOptions.js";

export default function Tasks() {
  const isEmployee = localStorage.getItem("role") === "employee";
  const staff = useOptions(isEmployee ? null : "/staff", (s) => s.name, (s) => s.role === "employee");

  return (
    <ResourcePage title="Tasks" url="/tasks"
      columns={["id", "milestone_id", "title", "assignee_id"]}
      fields={isEmployee ? undefined : [
        { name: "milestone_id", label: "Milestone ID (see Projects)", type: "number" },
        { name: "title", label: "Task title" },
        { name: "assignee_id", label: "Employee", options: staff },
      ]}
      actions={(row, send) => (
        <Choice value={row.status} options={["todo", "in_progress", "done"]}
          onChange={(status) => send("put", `/tasks/${row.id}`, { status, progress_note: row.progress_note })} />
      )} />
  );
}
