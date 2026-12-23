import { createRouter, createWebHistory } from 'vue-router'
import { session } from '@/session'
import { pageTitle } from '@/composables/usePageTitle'

const EDIT = { edit: true }

const routes = [
  { path: '/login', name: 'Login', component: () => import('@/pages/Login.vue'), meta: { title: 'Sign in', public: true } },
  { path: '/', name: 'Rooms', component: () => import('@/pages/Rooms.vue'), meta: { title: 'Classrooms', blurb: 'Rooms, benches, seats and live occupancy.' } },
  { path: '/rooms/new', name: 'RoomNew', component: () => import('@/pages/RoomForm.vue'), meta: { title: 'New room', back: 'Rooms', sub: true, ...EDIT } },
  { path: '/rooms/:room', name: 'Room', component: () => import('@/pages/Room.vue'), props: true, meta: { title: 'Room', back: 'Rooms', sub: true } },
  { path: '/rooms/:room/edit', name: 'RoomEdit', component: () => import('@/pages/RoomForm.vue'), props: true, meta: { title: 'Edit room', back: 'Room', sub: true, ...EDIT } },
  { path: '/rooms/:room/slots/new', name: 'SlotNew', component: () => import('@/pages/SlotForm.vue'), props: true, meta: { title: 'Add a class', back: 'Room', sub: true, ...EDIT } },
  { path: '/rooms/:room/slots/:slotId', name: 'SlotEdit', component: () => import('@/pages/SlotForm.vue'), props: true, meta: { title: 'Edit class', back: 'Room', sub: true, ...EDIT } },
  { path: '/timetable', name: 'Timetable', component: () => import('@/pages/Timetable.vue'), meta: { title: 'Timetable', blurb: 'Which class sits in which room, day by day.' } },
  { path: '/students', name: 'Students', component: () => import('@/pages/Students.vue'), meta: { title: 'Students', blurb: 'Active students by standard, batch, boys and girls.' } },
  { path: '/:pathMatch(.*)*', name: 'NotFound', component: () => import('@/pages/NotFound.vue'), meta: { title: 'Not found', sub: true, back: 'Rooms' } },
]

const router = createRouter({
  history: createWebHistory('/class-capacity'),
  routes,
  scrollBehavior: (to, from, saved) => saved || { top: 0 },
})

// The server already redirects on first load; this covers in-app navigation and a cached shell.
router.beforeEach((to) => {
  const allowed = Boolean(session.user.has_access)
  if (to.meta.public) {
    if (!allowed) return true
    const target = typeof to.query.redirect === 'string' ? to.query.redirect : '/'
    return target.startsWith('/') && !target.startsWith('//') && !target.startsWith('/login') ? target : '/'
  }
  if (!allowed) return to.fullPath === '/' ? { name: 'Login' } : { name: 'Login', query: { redirect: to.fullPath } }
  if (to.meta.edit && !session.canEdit()) return { name: 'Rooms' }
  return true
})

router.afterEach((to) => {
  pageTitle.value = ''
  document.title = `${to.meta.title || 'Class Capacity'} – BB Academy Class Capacity`
})

export default router
