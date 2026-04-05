-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Хост: 127.0.0.1
-- Время создания: Апр 03 2026 г., 14:43
-- Версия сервера: 10.4.32-MariaDB
-- Версия PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";

CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL,
  `name` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
(1, 'Can add permission', 1, 'add_permission'),
(2, 'Can change permission', 1, 'change_permission'),
(3, 'Can delete permission', 1, 'delete_permission'),
(4, 'Can view permission', 1, 'view_permission'),
(5, 'Can add group', 2, 'add_group'),
(6, 'Can change group', 2, 'change_group'),
(7, 'Can delete group', 2, 'delete_group'),
(8, 'Can view group', 2, 'view_group'),
(9, 'Can add user', 3, 'add_user'),
(10, 'Can change user', 3, 'change_user'),
(11, 'Can delete user', 3, 'delete_user'),
(12, 'Can view user', 3, 'view_user'),
(13, 'Can add content type', 4, 'add_contenttype'),
(14, 'Can change content type', 4, 'change_contenttype'),
(15, 'Can delete content type', 4, 'delete_contenttype'),
(16, 'Can view content type', 4, 'view_contenttype'),
(17, 'Can add user', 5, 'add_user'),
(18, 'Can change user', 5, 'change_user'),
(19, 'Can delete user', 5, 'delete_user'),
(20, 'Can view user', 5, 'view_user'),
(21, 'Can add user token', 6, 'add_usertoken'),
(22, 'Can change user token', 6, 'change_usertoken'),
(23, 'Can delete user token', 6, 'delete_usertoken'),
(24, 'Can view user token', 6, 'view_usertoken'),
(25, 'Can add chat', 7, 'add_chat'),
(26, 'Can change chat', 7, 'change_chat'),
(27, 'Can delete chat', 7, 'delete_chat'),
(28, 'Can view chat', 7, 'view_chat'),
(29, 'Can add chat user', 8, 'add_chatuser'),
(30, 'Can change chat user', 8, 'change_chatuser'),
(31, 'Can delete chat user', 8, 'delete_chatuser'),
(32, 'Can view chat user', 8, 'view_chatuser'),
(33, 'Can add message', 9, 'add_message'),
(34, 'Can change message', 9, 'change_message'),
(35, 'Can delete message', 9, 'delete_message'),
(36, 'Can view message', 9, 'view_message'),
(37, 'Can add message file', 10, 'add_messagefile'),
(38, 'Can change message file', 10, 'change_messagefile'),
(39, 'Can delete message file', 10, 'delete_messagefile'),
(40, 'Can view message file', 10, 'view_messagefile');

CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `auth_user_groups` (
  `id` bigint(20) NOT NULL,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `auth_user_user_permissions` (
  `id` bigint(20) NOT NULL,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `chats` (
  `id` bigint(20) NOT NULL,
  `type` varchar(1) NOT NULL,
  `name` varchar(50) DEFAULT NULL,
  `image` varchar(200) DEFAULT NULL,
  `uuid` char(32) NOT NULL,
  `last_message_id` bigint(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `chat_users` (
  `id` bigint(20) NOT NULL,
  `chat_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `role` varchar(1) NOT NULL,
  `last_message_read` bigint(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
(2, 'auth', 'group'),
(1, 'auth', 'permission'),
(3, 'auth', 'user'),
(7, 'chats', 'chat'),
(8, 'chats', 'chatuser'),
(4, 'contenttypes', 'contenttype'),
(9, 'messages', 'message'),
(10, 'messages', 'messagefile'),
(6, 'tokens', 'usertoken'),
(5, 'users', 'user');

CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
(1, 'contenttypes', '0001_initial', '2026-04-03 12:43:06.803221'),
(2, 'contenttypes', '0002_remove_content_type_name', '2026-04-03 12:43:06.859799'),
(3, 'auth', '0001_initial', '2026-04-03 12:43:07.244282'),
(4, 'auth', '0002_alter_permission_name_max_length', '2026-04-03 12:43:07.282564'),
(5, 'auth', '0003_alter_user_email_max_length', '2026-04-03 12:43:07.294030'),
(6, 'auth', '0004_alter_user_username_opts', '2026-04-03 12:43:07.299753'),
(7, 'auth', '0005_alter_user_last_login_null', '2026-04-03 12:43:07.329139'),
(8, 'auth', '0006_require_contenttypes_0002', '2026-04-03 12:43:07.334450'),
(9, 'auth', '0007_alter_validators_add_error_messages', '2026-04-03 12:43:07.340456'),
(10, 'auth', '0008_alter_user_username_max_length', '2026-04-03 12:43:07.349585'),
(11, 'auth', '0009_alter_user_last_name_max_length', '2026-04-03 12:43:07.360316'),
(12, 'auth', '0010_alter_group_name_max_length', '2026-04-03 12:43:07.367623'),
(13, 'auth', '0011_update_proxy_permissions', '2026-04-03 12:43:07.374835'),
(14, 'auth', '0012_alter_user_first_name_max_length', '2026-04-03 12:43:07.383949'),
(15, 'users', '0001_initial', '2026-04-03 12:43:07.401836'),
(16, 'users', '0002_alter_user_image', '2026-04-03 12:43:07.438653'),
(17, 'chats', '0001_initial', '2026-04-03 12:43:07.540470'),
(18, 'chats', '0002_alter_chatuser_chat_alter_chatuser_user', '2026-04-03 12:43:07.547694'),
(19, 'chats', '0003_chat_uuid', '2026-04-03 12:43:07.584129'),
(20, 'chats', '0004_chatuser_role', '2026-04-03 12:43:07.595869'),
(21, 'messages', '0001_initial', '2026-04-03 12:43:07.719089'),
(22, 'messages', '0002_message_type', '2026-04-03 12:43:07.719089'),
(23, 'chats', '0005_remove_chat_last_message_id_chat_last_message_and_more', '2026-04-03 12:43:07.818041'),
(24, 'chats', '0006_alter_chat_last_message', '2026-04-03 12:43:07.833962'),
(25, 'chats', '0007_alter_chatuser_last_message_read', '2026-04-03 12:43:08.353005'),
(26, 'chats', '0008_remove_chatuser_last_message_read', '2026-04-03 12:43:08.367229'),
(27, 'chats', '0009_chatuser_last_message_read', '2026-04-03 12:43:08.379308'),
(28, 'messages', '0003_alter_message_answer_to_alter_message_reply_to', '2026-04-03 12:43:08.452024'),
(29, 'tokens', '0001_initial', '2026-04-03 12:43:08.504114'),
(30, 'tokens', '0002_alter_usertoken_end_date_alter_usertoken_token', '2026-04-03 12:43:08.583761');

CREATE TABLE `messages` (
  `id` bigint(20) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `text` varchar(4096) DEFAULT NULL,
  `answer_to` bigint(20) DEFAULT NULL,
  `reply_to` bigint(20) DEFAULT NULL,
  `chat_id` bigint(20) NOT NULL,
  `user_id` bigint(20) DEFAULT NULL,
  `type` varchar(5) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `message_files` (
  `id` bigint(20) NOT NULL,
  `path` varchar(200) NOT NULL,
  `type` varchar(3) NOT NULL,
  `file_name` varchar(200) NOT NULL,
  `file_size` bigint(20) UNSIGNED NOT NULL CHECK (`file_size` >= 0),
  `message_id` bigint(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `users` (
  `id` bigint(20) NOT NULL,
  `login` varchar(20) NOT NULL,
  `password` varchar(200) NOT NULL,
  `full_name` varchar(50) NOT NULL,
  `description` varchar(200) NOT NULL,
  `image` varchar(200) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `user_tokens` (
  `user_id` bigint(20) NOT NULL,
  `token` varchar(100) DEFAULT NULL,
  `end_date` datetime(6) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

ALTER TABLE `auth_group`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

ALTER TABLE `auth_group_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  ADD KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`);

ALTER TABLE `auth_permission`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`);

ALTER TABLE `auth_user`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

ALTER TABLE `auth_user_groups`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  ADD KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`);

ALTER TABLE `auth_user_user_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  ADD KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`);

ALTER TABLE `chats`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uuid` (`uuid`),
  ADD KEY `chats_last_message_id_bf288d32_fk_messages_id` (`last_message_id`);

ALTER TABLE `chat_users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `chat_users_chat_id_user_id_4b2d6402_uniq` (`chat_id`,`user_id`),
  ADD KEY `chat_users_user_id_431ebf5b_fk_users_id` (`user_id`);

ALTER TABLE `django_content_type`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`);

ALTER TABLE `django_migrations`
  ADD PRIMARY KEY (`id`);

ALTER TABLE `messages`
  ADD PRIMARY KEY (`id`),
  ADD KEY `messages_chat_id_c921b202_fk_chats_id` (`chat_id`),
  ADD KEY `messages_user_id_70242949_fk_users_id` (`user_id`);

ALTER TABLE `message_files`
  ADD PRIMARY KEY (`id`),
  ADD KEY `message_files_message_id_da4c69dc_fk_messages_id` (`message_id`);

ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `login` (`login`);

ALTER TABLE `user_tokens`
  ADD PRIMARY KEY (`user_id`),
  ADD UNIQUE KEY `token` (`token`);

ALTER TABLE `auth_group`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `auth_group_permissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

ALTER TABLE `auth_permission`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=41;

ALTER TABLE `auth_user`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `auth_user_groups`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

ALTER TABLE `auth_user_user_permissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

ALTER TABLE `chats`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

ALTER TABLE `chat_users`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

ALTER TABLE `django_content_type`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

ALTER TABLE `django_migrations`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=31;

ALTER TABLE `messages`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

ALTER TABLE `message_files`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

ALTER TABLE `users`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

ALTER TABLE `auth_group_permissions`
  ADD CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`);

ALTER TABLE `auth_permission`
  ADD CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`);

ALTER TABLE `auth_user_groups`
  ADD CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  ADD CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);

ALTER TABLE `auth_user_user_permissions`
  ADD CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);

ALTER TABLE `chats`
  ADD CONSTRAINT `chats_last_message_id_bf288d32_fk_messages_id` FOREIGN KEY (`last_message_id`) REFERENCES `messages` (`id`);

ALTER TABLE `chat_users`
  ADD CONSTRAINT `chat_users_chat_id_8dd13625_fk_chats_id` FOREIGN KEY (`chat_id`) REFERENCES `chats` (`id`),
  ADD CONSTRAINT `chat_users_user_id_431ebf5b_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

ALTER TABLE `messages`
  ADD CONSTRAINT `messages_chat_id_c921b202_fk_chats_id` FOREIGN KEY (`chat_id`) REFERENCES `chats` (`id`),
  ADD CONSTRAINT `messages_user_id_70242949_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

ALTER TABLE `message_files`
  ADD CONSTRAINT `message_files_message_id_da4c69dc_fk_messages_id` FOREIGN KEY (`message_id`) REFERENCES `messages` (`id`);

ALTER TABLE `user_tokens`
  ADD CONSTRAINT `user_tokens_user_id_31273822_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);
COMMIT;