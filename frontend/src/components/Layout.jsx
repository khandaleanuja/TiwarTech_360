import { NavLink, Outlet } from "react-router-dom";
import { AppBar, Box, Button, Drawer, List, ListItemButton, ListItemText, Toolbar, Typography } from "@mui/material";
import { logout } from "../api.js";

const WIDTH = 210;

export default function Layout({ items }) {
  return (
    <Box sx={{ display: "flex" }}>
      <AppBar position="fixed" sx={{ zIndex: (t) => t.zIndex.drawer + 1 }}>
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1 }}>TiwariTech 360</Typography>
          <Typography sx={{ mr: 2 }}>{localStorage.getItem("name")}</Typography>
          <Button color="inherit" onClick={logout}>Logout</Button>
        </Toolbar>
      </AppBar>
      <Drawer variant="permanent" sx={{ width: WIDTH, "& .MuiDrawer-paper": { width: WIDTH } }}>
        <Toolbar />
        <List>
          {items.map((item) => (
            <ListItemButton key={item.path} component={NavLink} to={item.path} end
              sx={{ "&.active": { bgcolor: "action.selected" } }}>
              <ListItemText primary={item.label} />
            </ListItemButton>
          ))}
        </List>
      </Drawer>
      <Box component="main" sx={{ flexGrow: 1, p: 3 }}>
        <Toolbar />
        <Outlet />
      </Box>
    </Box>
  );
}
