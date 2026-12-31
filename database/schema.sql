CREATE DATABASE IF NOT EXISTS tiwaritech360;
USE tiwaritech360;

CREATE TABLE organisations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(150) NOT NULL,
  address VARCHAR(255),
  phone VARCHAR(20),
  status ENUM('pending','approved','suspended') NOT NULL DEFAULT 'pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  organisation_id INT NULL,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('super_admin','business_admin','project_manager','sales','employee','client') NOT NULL,
  FOREIGN KEY (organisation_id) REFERENCES organisations(id)
);

CREATE TABLE services (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(150) NOT NULL,
  description TEXT,
  is_visible BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE enquiries (
  id INT AUTO_INCREMENT PRIMARY KEY,
  organisation_id INT NULL,
  service_id INT NOT NULL,
  contact_name VARCHAR(100) NOT NULL,
  contact_email VARCHAR(150) NOT NULL,
  requirements TEXT NOT NULL,
  status ENUM('new','in_review','closed') NOT NULL DEFAULT 'new',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organisation_id) REFERENCES organisations(id),
  FOREIGN KEY (service_id) REFERENCES services(id)
);

CREATE TABLE leads (
  id INT AUTO_INCREMENT PRIMARY KEY,
  enquiry_id INT NOT NULL,
  owner_id INT,
  stage ENUM('new','contacted','qualified','proposal','negotiation','won','lost') NOT NULL DEFAULT 'new',
  follow_up_date DATE,
  notes TEXT,
  FOREIGN KEY (enquiry_id) REFERENCES enquiries(id),
  FOREIGN KEY (owner_id) REFERENCES users(id)
);

CREATE TABLE quotations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  lead_id INT NOT NULL,
  organisation_id INT NOT NULL,
  scope TEXT NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  tax DECIMAL(12,2) NOT NULL DEFAULT 0,
  valid_until DATE,
  status ENUM('draft','sent','approved','rejected') NOT NULL DEFAULT 'draft',
  client_comment TEXT,
  decided_by INT,
  decided_at DATETIME,
  FOREIGN KEY (lead_id) REFERENCES leads(id),
  FOREIGN KEY (organisation_id) REFERENCES organisations(id),
  FOREIGN KEY (decided_by) REFERENCES users(id)
);

CREATE TABLE projects (
  id INT AUTO_INCREMENT PRIMARY KEY,
  quotation_id INT NOT NULL UNIQUE,
  organisation_id INT NOT NULL,
  manager_id INT,
  name VARCHAR(150) NOT NULL,
  start_date DATE,
  target_date DATE,
  status ENUM('planned','active','completed') NOT NULL DEFAULT 'planned',
  FOREIGN KEY (quotation_id) REFERENCES quotations(id),
  FOREIGN KEY (organisation_id) REFERENCES organisations(id),
  FOREIGN KEY (manager_id) REFERENCES users(id)
);

CREATE TABLE milestones (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_id INT NOT NULL,
  title VARCHAR(150) NOT NULL,
  due_date DATE,
  FOREIGN KEY (project_id) REFERENCES projects(id)
);

CREATE TABLE tasks (
  id INT AUTO_INCREMENT PRIMARY KEY,
  milestone_id INT NOT NULL,
  assignee_id INT,
  title VARCHAR(150) NOT NULL,
  due_date DATE,
  status ENUM('todo','in_progress','done') NOT NULL DEFAULT 'todo',
  progress_note TEXT,
  FOREIGN KEY (milestone_id) REFERENCES milestones(id),
  FOREIGN KEY (assignee_id) REFERENCES users(id)
);

CREATE TABLE tickets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  organisation_id INT NOT NULL,
  raised_by INT NOT NULL,
  assignee_id INT,
  category VARCHAR(50) NOT NULL,
  priority ENUM('low','medium','high') NOT NULL DEFAULT 'medium',
  description TEXT NOT NULL,
  status ENUM('open','in_progress','resolved','closed') NOT NULL DEFAULT 'open',
  response TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organisation_id) REFERENCES organisations(id),
  FOREIGN KEY (raised_by) REFERENCES users(id),
  FOREIGN KEY (assignee_id) REFERENCES users(id)
);

CREATE TABLE invoices (
  id INT AUTO_INCREMENT PRIMARY KEY,
  invoice_number VARCHAR(30) NOT NULL UNIQUE,
  project_id INT NOT NULL,
  issue_date DATE NOT NULL,
  due_date DATE NOT NULL,
  total DECIMAL(12,2) NOT NULL,
  status ENUM('unpaid','partially_paid','paid','cancelled') NOT NULL DEFAULT 'unpaid',
  FOREIGN KEY (project_id) REFERENCES projects(id)
);

CREATE TABLE payments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  invoice_id INT NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  reference VARCHAR(100),
  paid_on DATE NOT NULL,
  FOREIGN KEY (invoice_id) REFERENCES invoices(id)
);

INSERT INTO services (name) VALUES
('Cloud Migration'),('Data Analytics & BI'),('Data Engineering'),('Custom AI Agents'),
('Cybersecurity & VAPT Audits'),('QA & Software Testing'),('ERP & CRM'),
('API Integration & AMC'),('IT Staff Augmentation'),('UI/UX & Legacy Modernisation');
