import { createRouter, createWebHistory } from 'vue-router'

import PageNotFound from '../views/NotFound.vue'
import PageAuth from '../views/Auth.vue'
import PageReg from '../views/Reg.vue'
import PageChats from '../views/Chats.vue'
import PageUsers from '../views/Users.vue'
import PageProfile from '../views/Profile.vue'
import PageProfileEdit from '../views/ProfileEdit.vue'
import PageCreateChat from '../views/CreateChat.vue'
import PageEditChat from '../views/EditChat.vue'
import PageChatUsers from '../views/ChatUsers.vue'
import PageChatUsersAdd from '../views/ChatUsersAdd.vue'
import PageChat from '../views/Chat.vue'

const routes = [
    { path: '/', redirect: { name: 'Auth' } },
    { path: '/authorisation', name: 'Auth', component: PageAuth },
    { path: '/registration', name: 'Reg', component: PageReg },
    { path: '/chats', name: 'Chats', component: PageChats },
    { path: '/users', name: 'Users', component: PageUsers },
    { path: '/profile', name: 'Profile', component: PageProfile },
    { path: '/profile/:login', name: 'ProfileWithLogin', component: PageProfile },
    { path: '/profile_edit', name: 'ProfileEdit', component: PageProfileEdit },
    { path: '/create_chat', name: 'CreateChat', component: PageCreateChat },
    { path: '/chat/:uuid', name: 'Chat', component: PageChat },
    { path: '/chat/:uuid/edit', name: 'EditChat', component: PageEditChat },
    { path: '/chat/:uuid/users', name: 'ChatUsers', component: PageChatUsers },
    { path: '/chat/:uuid/add_users', name: 'ChatUsersAdd', component: PageChatUsersAdd },

    { path: '/:pathMatch(.*)*', name: 'NotFound', component: PageNotFound },
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

export default router