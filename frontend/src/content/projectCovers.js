const coverByProject = new Map([
  ['autoaptupdate', '/project-covers/auto-apt-update.png'],
  ['cybersecurityvakansiya', '/project-covers/cyber-vakansiya.jpeg'],
  ['cybervakansiya', '/project-covers/cyber-vakansiya.jpeg'],
  ['dsips', '/project-covers/dsips.webp'],
  ['ignorantpro', '/project-covers/ignorantpro.webp'],
  ['lids', '/project-covers/lids.webp'],
  ['persona', '/project-covers/persona.webp'],
  ['rockyouuzb', '/project-covers/rockyou-uzb.jpeg'],
  ['toolbook', '/project-covers/toolbook.png'],
])

const projectKey = (value) => String(value ?? '').toLowerCase().replace(/[^a-z0-9]/g, '')

export function projectBanner(project) {
  return coverByProject.get(projectKey(project.slug)) ?? coverByProject.get(projectKey(project.title))
}
