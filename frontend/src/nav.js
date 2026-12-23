import IconDoor from '~icons/lucide/door-open'
import IconCalendar from '~icons/lucide/calendar-clock'
import IconUsers from '~icons/lucide/users'

export const nav = [
  { key: 'rooms', label: 'Classrooms', shortLabel: 'Rooms', to: { name: 'Rooms' }, icon: IconDoor, match: ['Rooms', 'Room', 'RoomNew', 'RoomEdit', 'SlotNew', 'SlotEdit'] },
  { key: 'timetable', label: 'Timetable', shortLabel: 'Timetable', to: { name: 'Timetable' }, icon: IconCalendar, match: ['Timetable'] },
  { key: 'students', label: 'Students', shortLabel: 'Students', to: { name: 'Students' }, icon: IconUsers, match: ['Students'] },
]
