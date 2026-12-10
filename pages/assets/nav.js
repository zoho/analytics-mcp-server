/*
 * Site navigation: the single source of truth for the left-hand page list
 * and the Previous / Next links at the bottom of every page.
 *
 * Structure
 *   section  – a heading in the left nav ("Local", "Remote", ...)
 *   items    – pages or folders inside a section
 *   folder   – an item with `children`; it expands/collapses in the nav
 *   page     – an item with `href`
 *
 * To add a sub-page: create the .html file (copy an existing sub-page such as
 * plugins-release-notes.html) and add one line to the folder's `children`.
 * To add a new folder: add an item with `title` and `children`.
 * The order here is also the Previous / Next order.
 */
window.SITE_NAV = [
  { section: 'Get started', items: [
    { title: 'Overview', href: 'index.html' }
  ]},
  { section: 'Local', items: [
    { title: 'Zoho Analytics Agent Plugin', children: [
      { title: 'Overview & Setup', href: 'plugins.html' },
      { title: 'Release Notes', href: 'plugins-release-notes.html' }
    ]}
  ]},
  { section: 'Remote', items: [
    { title: 'Zoho MCP', children: [
      { title: 'Overview', href: 'mcp-servers.html' },
      { title: 'Setup', href: 'mcp-setup.html' },
      { title: 'Tools Reference', href: 'mcp-tools.html' },
      { title: 'Release Notes', href: 'mcp-release-notes.html' }
    ]}
  ]}
];
