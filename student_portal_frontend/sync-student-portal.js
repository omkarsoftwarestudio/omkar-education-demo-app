var fs = require('fs');
var path = require('path');

var source = path.resolve(__dirname, '../omkar_edu_portal/omkar_edu_portal/public/frontend/index.html');
var target = path.resolve(__dirname, '../omkar_edu_portal/omkar_edu_portal/templates/legacy/student-portal.html');
var html = fs.readFileSync(source, 'utf8');
var csrfLine = '  <script> window.csrf_token = \'{{ csrf_token }}\'; </script>\n';
var marker = '</body>';
var at = html.indexOf(marker);

if (at < 0) {
  throw new Error('Body marker not found in built index.html');
}

html = html.slice(0, at) + csrfLine + html.slice(at);
fs.writeFileSync(target, html);
