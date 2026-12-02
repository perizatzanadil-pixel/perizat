
/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `roles` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `code` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `roles` WRITE;
/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` VALUES (1,'student','Студент','Каталогты қарайды, кітап брондайды, өз брондауларын басқарады'),(2,'librarian','Кітапханашы','Кітап қорын жүргізеді, брондауларды растайды, кітап береді және қабылдайды'),(3,'admin','Әкімші','Пайдаланушылар мен рөлдерді басқарады, статистика мен есептерді қарайды');
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `password` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `first_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `email` varchar(254) COLLATE utf8mb4_unicode_ci NOT NULL,
  `student_id` varchar(12) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `group_name` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `student_id` (`student_id`),
  KEY `users_role_id_1900a745_fk_roles_id` (`role_id`),
  CONSTRAINT `users_role_id_1900a745_fk_roles_id` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=236 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (221,'pbkdf2_sha256$1000000$uAeqPzisUGF3qTtXwgL9MK$sOYKKpZVtRaz3Iz9yUbTfB0vQ2gH4m6A2wP9iF3EyjI=',NULL,1,'admin@unilib.kz','Ғалым','Әкімшіұлы',1,1,'2026-11-24 18:15:23.588672','admin@unilib.kz',NULL,'','',3),(222,'pbkdf2_sha256$1000000$LTlFvBwae2IwMwuVeBsdeW$tAGTVS3utYYBa+uA4CM7zfvZ7HzTiYBwyVxwgQwjdAM=',NULL,0,'librarian@unilib.kz','Сәуле','Нұрғалиева',0,1,'2026-11-24 18:15:23.756786','librarian@unilib.kz',NULL,'','',2),(223,'pbkdf2_sha256$1000000$BROF2A3NYRcaAADkvB4bUe$X2VKSBiVOAWKMMCyCYPPsky1Hbjd3i96dMfqm3TF6mY=',NULL,0,'librarian2@unilib.kz','Гүлнар','Есенова',0,1,'2026-11-24 18:15:23.915001','librarian2@unilib.kz',NULL,'','',2),(224,'pbkdf2_sha256$1000000$BnkUVW3PliDvnsHpmjRIkQ$QSVf9zhw7BvQko5PlMej7m3lbpaX6wK/enrzi0IgXjg=',NULL,0,'student@unilib.kz','Айгерім','Сапарова',0,1,'2026-11-24 18:15:24.073455','student@unilib.kz','20230001','ИТ-21','',1),(225,'pbkdf2_sha256$1000000$cwT394dn8rS4vH6fkZTIuI$XiX5B7SCuBWwVtTiCwBz0oXCkwlXIFK9R4tATgGtEj4=',NULL,0,'student2@unilib.kz','Нұрлан','Әбілов',0,1,'2026-11-24 18:15:24.243020','student2@unilib.kz','20230002','ИТ-21','',1),(226,'pbkdf2_sha256$1000000$f16qWBpn51WCRV626BHJFc$tkS6dunrvCCSC6pbU1D7neDbwrIMVV6L0/aJY/fdGfI=',NULL,0,'student3@unilib.kz','Дана','Жұмабаева',0,1,'2026-11-24 18:15:24.403633','student3@unilib.kz','20230003','ИТ-22','',1),(227,'pbkdf2_sha256$1000000$tiu6Xs3rRidBkdD57Wa93x$tPrwB4zpf+LT+5RO1y+wNz208MIJLKc+dM9lvSNP9r8=',NULL,0,'student4@unilib.kz','Ерлан','Тоқтаров',0,1,'2026-11-24 18:15:24.580139','student4@unilib.kz','20230004','ИТ-22','',1),(228,'pbkdf2_sha256$1000000$YKVnfJdRNFcafMIh9MJcIn$PYDhXHZLuiOM/Li2/sRb1LM2lm4bXuguyTfIoFufxFo=',NULL,0,'student5@unilib.kz','Мадина','Қасымова',0,1,'2026-11-24 18:15:24.740067','student5@unilib.kz','20230005','ЭК-21','',1),(229,'pbkdf2_sha256$1000000$Xx7vMUB3ntZQjH9QzxqrmU$/Udc3nKniojfhzVeQynBiWVxr0t+seEDW50On9vMzNg=',NULL,0,'student6@unilib.kz','Арман','Серіков',0,1,'2026-11-24 18:15:24.899890','student6@unilib.kz','20230006','ЭК-21','',1),(230,'pbkdf2_sha256$1000000$bvoajIOwM4RsHcweFn9Ish$STOrzpQCjuApCRIfg+OzgvYOsvvTqP9StGBdsssEADo=',NULL,0,'student7@unilib.kz','Әсел','Бекова',0,1,'2026-11-24 18:15:25.061644','student7@unilib.kz','20230007','ПМ-23','',1),(231,'pbkdf2_sha256$1000000$u8AcO4iZveZ4UWYRn2gYmm$pmAxUafPMm8eWoiMr1ER/049RiMX/9lRkSl6ebALkzU=',NULL,0,'student8@unilib.kz','Нұрсұлтан','Омаров',0,1,'2026-11-24 18:15:25.240823','student8@unilib.kz','20230008','ПМ-23','',1),(232,'pbkdf2_sha256$1000000$svdqb7QrKNrhSV7hBnjPMm$q/aDM3SM1dJiaw5TGjk0Q5isLedPtHTJ6vjlgAodWng=',NULL,0,'student9@unilib.kz','Жанель','Ахметова',0,1,'2026-11-24 18:15:25.446721','student9@unilib.kz','20230009','ИТ-23','',1),(233,'pbkdf2_sha256$1000000$sGMbhErz67bPcJ7Hjpfrv4$8ghFrDuvYThdIN0biP8pJ5x4aF2EeB97hxKe0k4y6sA=',NULL,0,'student10@unilib.kz','Бауыржан','Мұқанов',0,1,'2026-11-24 18:15:25.610057','student10@unilib.kz','20230010','ИТ-23','',1),(234,'pbkdf2_sha256$1000000$XDSrPUM2IUCIoBXY90NP29$sy3+KzIxZpyO20GB8VC2UBZett+z9655n4Oa+Jprqys=',NULL,0,'student11@unilib.kz','Томирис','Әлиева',0,1,'2026-11-24 18:15:25.769101','student11@unilib.kz','20230011','ФЛ-22','',1),(235,'pbkdf2_sha256$1000000$07IJrSqu2euKSUCTrLfb04$v8Zh50LQnIuP33/HYwQdSZyfaBcMuRcEw6pW3aaPFkI=',NULL,0,'student12@unilib.kz','Санжар','Иманов',0,1,'2026-11-24 18:15:25.928939','student12@unilib.kz','20230012','ФЛ-22','',1);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categories` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=46 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `categories` WRITE;
/*!40000 ALTER TABLE `categories` DISABLE KEYS */;
INSERT INTO `categories` VALUES (37,'Бағдарламалау','Бағдарламалау тілдері және код сапасы'),(38,'Деректер базасы','Деректер базасын жобалау және басқару жүйелері'),(39,'Бағдарламалық инженерия','Талаптар, жобалау, UML, үлгілер'),(40,'Алгоритмдер','Алгоритмдер мен деректер құрылымдары'),(41,'Жасанды интеллект','Машиналық оқыту және ЖИ әдістері'),(42,'Компьютерлік желілер','Желілік технологиялар мен хаттамалар'),(43,'Математика','Математикалық талдау және сызықтық алгебра'),(44,'Экономика','Экономикалық теория негіздері'),(45,'Көркем әдебиет','Қазақ және әлем әдебиеті');
/*!40000 ALTER TABLE `categories` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `authors`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `authors` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `full_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `country` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `authors_full_name_872743a8` (`full_name`)
) ENGINE=InnoDB AUTO_INCREMENT=172 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `authors` WRITE;
/*!40000 ALTER TABLE `authors` DISABLE KEYS */;
INSERT INTO `authors` VALUES (139,'Eric Matthes',''),(140,'Luciano Ramalho',''),(141,'Robert C. Martin',''),(142,'Erich Gamma',''),(143,'Richard Helm',''),(144,'Ralph Johnson',''),(145,'John Vlissides',''),(146,'Abraham Silberschatz',''),(147,'Henry F. Korth',''),(148,'S. Sudarshan',''),(149,'Ramez Elmasri',''),(150,'Shamkant B. Navathe',''),(151,'Ian Sommerville',''),(152,'Martin Fowler',''),(153,'Thomas H. Cormen',''),(154,'Charles E. Leiserson',''),(155,'Ronald L. Rivest',''),(156,'Clifford Stein',''),(157,'Stuart Russell',''),(158,'Peter Norvig',''),(159,'Ian Goodfellow',''),(160,'Yoshua Bengio',''),(161,'Aaron Courville',''),(162,'Andrew S. Tanenbaum',''),(163,'David J. Wetherall',''),(164,'James Stewart',''),(165,'David C. Lay',''),(166,'Steven R. Lay',''),(167,'Judi J. McDonald',''),(168,'N. Gregory Mankiw',''),(169,'Михаил Булгаков',''),(170,'Міржақып Дулатұлы',''),(171,'Бердібек Соқпақбаев','');
/*!40000 ALTER TABLE `authors` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `books`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `books` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `isbn` varchar(13) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `publisher` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `year` smallint unsigned NOT NULL,
  `pages` smallint unsigned DEFAULT NULL,
  `language` varchar(2) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `category_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `isbn` (`isbn`),
  KEY `books_category_id_1efdc3d3_fk_categories_id` (`category_id`),
  KEY `books_title_6e7eff41` (`title`),
  CONSTRAINT `books_category_id_1efdc3d3_fk_categories_id` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`),
  CONSTRAINT `books_chk_1` CHECK ((`year` >= 0)),
  CONSTRAINT `books_chk_2` CHECK ((`pages` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=100 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `books` WRITE;
/*!40000 ALTER TABLE `books` DISABLE KEYS */;
INSERT INTO `books` VALUES (82,'Python Crash Course',NULL,'No Starch Press',2023,NULL,'en','Python тілін практикалық жобалар арқылы үйретуге арналған кіріспе курс.','2026-11-24 18:15:26.104600',37),(83,'Fluent Python',NULL,'O\'Reilly Media',2022,NULL,'en','Python тілінің деректер моделі мен идиомаларын терең түсіндіретін кітап.','2026-11-24 18:15:31.214738',37),(84,'Clean Code',NULL,'Prentice Hall',2008,NULL,'en','Оқылатын және сүйемелдеуге ыңғайлы код жазу қағидаттары.','2026-11-24 18:15:26.114943',37),(85,'Design Patterns',NULL,'Addison-Wesley',1994,NULL,'en','Объектіге бағытталған жобалаудың 23 классикалық үлгісі.','2026-11-24 18:15:26.120278',39),(86,'Database System Concepts',NULL,'McGraw-Hill',2019,NULL,'en','Реляциялық модель, SQL, транзакциялар және сақтау құрылымдары.','2026-11-24 18:15:26.130296',38),(87,'Fundamentals of Database Systems',NULL,'Pearson',2016,NULL,'en','ER-модельдеу, нормализация және ДҚБЖ архитектурасы.','2026-11-24 18:15:26.138835',38),(88,'Software Engineering',NULL,'Pearson',2015,NULL,'en','Бағдарламалық жасақтаманың өмірлік циклі, талаптар инженериясы және тестілеу.','2026-11-24 18:15:26.145118',39),(89,'UML Distilled',NULL,'Addison-Wesley',2003,NULL,'en','UML диаграммаларын практикада қолданудың қысқаша нұсқаулығы.','2026-11-24 18:15:26.150141',39),(90,'Introduction to Algorithms',NULL,'MIT Press',2022,NULL,'en','Алгоритмдерді талдау мен жобалаудың іргелі оқулығы.','2026-11-24 18:15:26.153606',40),(91,'Artificial Intelligence: A Modern Approach',NULL,'Pearson',2020,NULL,'en','Жасанды интеллекттің негізгі әдістеріне жүйелі шолу.','2026-11-24 18:15:26.162883',41),(92,'Deep Learning',NULL,'MIT Press',2016,NULL,'en','Терең нейрондық желілердің теориялық негіздері.','2026-11-24 18:15:26.168538',41),(93,'Computer Networks',NULL,'Pearson',2011,NULL,'en','Желілік модельдер мен хаттамаларды деңгейлер бойынша қарастырады.','2026-11-24 18:15:26.175940',42),(94,'Calculus',NULL,'Cengage Learning',2015,NULL,'en','Бір және көп айнымалы функциялардың математикалық талдауы.','2026-11-24 18:15:26.182258',43),(95,'Linear Algebra and Its Applications',NULL,'Pearson',2016,NULL,'en','Сызықтық алгебра және оның қолданбалары.','2026-11-24 18:15:26.190003',43),(96,'Principles of Economics',NULL,'Cengage Learning',2020,NULL,'en','Микро- және макроэкономиканың негізгі қағидаттары.','2026-11-24 18:15:26.198861',44),(97,'Мастер и Маргарита',NULL,'',1967,NULL,'ru','Роман. Демо-каталогта жылы ретінде алғашқы басылым жылы көрсетілген.','2026-11-24 18:15:26.202920',45),(98,'Бақытсыз Жамал',NULL,'',1910,NULL,'kk','Қазақ әдебиетіндегі алғашқы романдардың бірі. Жылы — алғашқы басылым жылы.','2026-11-24 18:15:26.206703',45),(99,'Менің атым Қожа',NULL,'',1957,NULL,'kk','Мектеп оқушысы туралы повесть. Жылы — алғашқы басылым жылы.','2026-11-24 18:15:26.210694',45);
/*!40000 ALTER TABLE `books` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `book_authors`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `book_authors` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `position` smallint unsigned NOT NULL,
  `author_id` bigint NOT NULL,
  `book_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_book_author` (`book_id`,`author_id`),
  KEY `book_authors_author_id_ea39dbe4_fk_authors_id` (`author_id`),
  CONSTRAINT `book_authors_author_id_ea39dbe4_fk_authors_id` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`),
  CONSTRAINT `book_authors_book_id_a678937d_fk_books_id` FOREIGN KEY (`book_id`) REFERENCES `books` (`id`),
  CONSTRAINT `book_authors_chk_1` CHECK ((`position` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=172 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `book_authors` WRITE;
/*!40000 ALTER TABLE `book_authors` DISABLE KEYS */;
INSERT INTO `book_authors` VALUES (139,1,139,82),(140,1,140,83),(141,1,141,84),(142,1,142,85),(143,2,143,85),(144,3,144,85),(145,4,145,85),(146,1,146,86),(147,2,147,86),(148,3,148,86),(149,1,149,87),(150,2,150,87),(151,1,151,88),(152,1,152,89),(153,1,153,90),(154,2,154,90),(155,3,155,90),(156,4,156,90),(157,1,157,91),(158,2,158,91),(159,1,159,92),(160,2,160,92),(161,3,161,92),(162,1,162,93),(163,2,163,93),(164,1,164,94),(165,1,165,95),(166,2,166,95),(167,3,167,95),(168,1,168,96),(169,1,169,97),(170,1,170,98),(171,1,171,99);
/*!40000 ALTER TABLE `book_authors` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `book_copies`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `book_copies` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `inventory_number` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `shelf` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `acquired_at` date NOT NULL,
  `book_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `inventory_number` (`inventory_number`),
  KEY `ix_copy_book_status` (`book_id`,`status`),
  KEY `book_copies_status_9cf27560` (`status`),
  CONSTRAINT `book_copies_book_id_1d35d3a8_fk_books_id` FOREIGN KEY (`book_id`) REFERENCES `books` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=287 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `book_copies` WRITE;
/*!40000 ALTER TABLE `book_copies` DISABLE KEYS */;
INSERT INTO `book_copies` VALUES (238,'INV-0082-001','borrowed','А-4','2024-07-23',82),(239,'INV-0082-002','available','А-17','2023-06-25',82),(240,'INV-0082-003','available','А-4','2025-02-05',82),(241,'INV-0082-004','available','А-20','2022-11-13',82),(242,'INV-0083-001','available','А-18','2023-12-29',83),(243,'INV-0083-002','available','А-19','2023-04-13',83),(244,'INV-0084-001','reserved','А-16','2023-01-23',84),(245,'INV-0084-002','available','А-15','2025-01-02',84),(246,'INV-0084-003','available','А-1','2022-11-28',84),(247,'INV-0085-001','available','В-3','2025-09-24',85),(248,'INV-0085-002','available','В-10','2025-10-20',85),(249,'INV-0086-001','reserved','Б-15','2026-04-15',86),(250,'INV-0086-002','available','Б-16','2024-08-03',86),(251,'INV-0086-003','available','Б-7','2024-02-15',86),(252,'INV-0086-004','available','Б-9','2024-05-26',86),(253,'INV-0087-001','reserved','Б-12','2024-03-29',87),(254,'INV-0087-002','available','Б-17','2025-12-03',87),(255,'INV-0087-003','available','Б-11','2025-11-06',87),(256,'INV-0088-001','reserved','В-18','2023-05-03',88),(257,'INV-0088-002','available','В-10','2024-09-26',88),(258,'INV-0088-003','available','В-15','2025-07-24',88),(259,'INV-0089-001','available','В-19','2024-08-14',89),(260,'INV-0089-002','available','В-1','2024-04-13',89),(261,'INV-0090-001','borrowed','Г-12','2023-10-07',90),(262,'INV-0090-002','available','Г-14','2025-11-04',90),(263,'INV-0090-003','available','Г-13','2023-01-25',90),(264,'INV-0091-001','available','Д-18','2023-07-23',91),(265,'INV-0091-002','available','Д-4','2023-12-19',91),(266,'INV-0092-001','reserved','Д-17','2022-12-26',92),(267,'INV-0093-001','borrowed','Е-16','2024-02-13',93),(268,'INV-0093-002','available','Е-17','2024-11-25',93),(269,'INV-0094-001','reserved','Ж-14','2023-03-10',94),(270,'INV-0094-002','repair','Ж-16','2023-06-23',94),(271,'INV-0094-003','available','Ж-17','2026-03-18',94),(272,'INV-0094-004','available','Ж-19','2025-02-03',94),(273,'INV-0094-005','available','Ж-5','2026-01-28',94),(274,'INV-0095-001','available','Ж-17','2025-10-10',95),(275,'INV-0095-002','available','Ж-20','2023-12-11',95),(276,'INV-0095-003','available','Ж-16','2025-07-21',95),(277,'INV-0096-001','borrowed','З-16','2025-01-25',96),(278,'INV-0096-002','available','З-4','2022-11-02',96),(279,'INV-0096-003','available','З-15','2023-09-20',96),(280,'INV-0097-001','available','И-18','2024-12-10',97),(281,'INV-0097-002','available','И-18','2024-02-05',97),(282,'INV-0098-001','available','И-10','2023-04-12',98),(283,'INV-0098-002','available','И-17','2023-09-01',98),(284,'INV-0099-001','available','И-13','2023-12-04',99),(285,'INV-0099-002','available','И-7','2024-09-13',99),(286,'INV-0099-003','available','И-9','2026-04-20',99);
/*!40000 ALTER TABLE `book_copies` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `reservations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reservations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `pickup_date` date NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `processed_at` datetime(6) DEFAULT NULL,
  `reject_reason` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `active_copy_lock` bigint unsigned DEFAULT NULL,
  `book_id` bigint NOT NULL,
  `copy_id` bigint NOT NULL,
  `processed_by_id` bigint DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `active_copy_lock` (`active_copy_lock`),
  KEY `reservations_book_id_6bb0a875_fk_books_id` (`book_id`),
  KEY `reservations_copy_id_0afd62be_fk_book_copies_id` (`copy_id`),
  KEY `reservations_processed_by_id_a34b74d4_fk_users_id` (`processed_by_id`),
  KEY `reservations_user_id_d03abc5b_fk_users_id` (`user_id`),
  KEY `reservations_status_3316acdb` (`status`),
  CONSTRAINT `reservations_book_id_6bb0a875_fk_books_id` FOREIGN KEY (`book_id`) REFERENCES `books` (`id`),
  CONSTRAINT `reservations_copy_id_0afd62be_fk_book_copies_id` FOREIGN KEY (`copy_id`) REFERENCES `book_copies` (`id`),
  CONSTRAINT `reservations_processed_by_id_a34b74d4_fk_users_id` FOREIGN KEY (`processed_by_id`) REFERENCES `users` (`id`),
  CONSTRAINT `reservations_user_id_d03abc5b_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `reservations_chk_1` CHECK ((`active_copy_lock` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=787 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `reservations` WRITE;
/*!40000 ALTER TABLE `reservations` DISABLE KEYS */;
INSERT INTO `reservations` VALUES (637,'issued','2026-07-15','2026-07-14 09:58:00.000000','2026-07-14 12:58:00.000000','',NULL,82,241,223,232),(638,'issued','2026-06-29','2026-06-27 04:53:00.000000','2026-06-27 07:53:00.000000','',NULL,89,260,223,230),(639,'cancelled','2026-09-12','2026-09-11 11:59:00.000000','2026-09-11 14:59:00.000000','',NULL,87,255,NULL,232),(640,'issued','2026-08-17','2026-08-14 05:12:00.000000','2026-08-14 08:12:00.000000','',NULL,97,281,223,231),(641,'issued','2026-07-01','2026-06-30 05:39:00.000000','2026-06-30 08:39:00.000000','',NULL,82,241,222,233),(642,'issued','2026-06-07','2026-06-07 09:09:00.000000','2026-06-07 12:09:00.000000','',NULL,82,240,223,234),(643,'rejected','2026-09-21','2026-09-20 11:37:00.000000','2026-09-20 14:37:00.000000','Дана жөндеуге жіберілді',NULL,93,267,223,232),(644,'cancelled','2026-06-22','2026-06-19 08:32:00.000000','2026-06-19 11:32:00.000000','',NULL,82,239,NULL,226),(645,'issued','2026-11-13','2026-11-13 05:24:00.000000','2026-11-13 08:24:00.000000','',NULL,89,259,223,230),(646,'cancelled','2026-07-11','2026-07-09 11:20:00.000000','2026-07-09 14:20:00.000000','',NULL,86,249,NULL,224),(647,'issued','2026-06-24','2026-06-23 13:51:00.000000','2026-06-23 16:51:00.000000','',NULL,97,281,222,231),(648,'issued','2026-09-21','2026-09-18 05:35:00.000000','2026-09-18 08:35:00.000000','',NULL,90,262,222,233),(649,'cancelled','2026-07-01','2026-06-30 04:28:00.000000','2026-06-30 07:28:00.000000','',NULL,97,280,NULL,234),(650,'cancelled','2026-10-13','2026-10-12 06:42:00.000000','2026-10-12 09:42:00.000000','',NULL,83,242,NULL,232),(651,'issued','2026-08-12','2026-08-10 08:11:00.000000','2026-08-10 11:11:00.000000','',NULL,87,254,223,225),(652,'cancelled','2026-07-23','2026-07-20 06:20:00.000000','2026-07-20 09:20:00.000000','',NULL,88,257,NULL,228),(653,'cancelled','2026-09-23','2026-09-23 07:00:00.000000','2026-09-23 10:00:00.000000','',NULL,89,260,NULL,225),(654,'issued','2026-11-11','2026-11-10 09:54:00.000000','2026-11-10 12:54:00.000000','',NULL,87,255,222,226),(655,'rejected','2026-06-26','2026-06-24 07:36:00.000000','2026-06-24 10:36:00.000000','Дана жөндеуге жіберілді',NULL,90,262,223,232),(656,'issued','2026-09-11','2026-09-10 05:27:00.000000','2026-09-10 08:27:00.000000','',NULL,91,264,222,225),(657,'issued','2026-06-10','2026-06-08 05:32:00.000000','2026-06-08 08:32:00.000000','',NULL,93,267,222,234),(658,'issued','2026-09-15','2026-09-12 05:00:00.000000','2026-09-12 08:00:00.000000','',NULL,97,280,223,228),(659,'issued','2026-08-31','2026-08-29 05:06:00.000000','2026-08-29 08:06:00.000000','',NULL,82,239,223,224),(660,'rejected','2026-11-08','2026-11-07 10:20:00.000000','2026-11-07 13:20:00.000000','Дана жөндеуге жіберілді',NULL,90,263,223,233),(661,'cancelled','2026-08-15','2026-08-13 12:43:00.000000','2026-08-13 15:43:00.000000','',NULL,87,255,NULL,225),(662,'issued','2026-07-30','2026-07-28 04:18:00.000000','2026-07-28 07:18:00.000000','',NULL,98,283,222,224),(663,'expired','2026-11-12','2026-11-11 12:21:00.000000','2026-11-11 15:21:00.000000','',NULL,94,271,NULL,233),(664,'issued','2026-06-11','2026-06-11 05:07:00.000000','2026-06-11 08:07:00.000000','',NULL,93,267,223,226),(665,'cancelled','2026-08-02','2026-07-31 13:08:00.000000','2026-07-31 16:08:00.000000','',NULL,91,265,NULL,224),(666,'expired','2026-09-21','2026-09-21 06:11:00.000000','2026-09-21 09:11:00.000000','',NULL,87,254,NULL,234),(667,'cancelled','2026-11-14','2026-11-11 04:17:00.000000','2026-11-11 07:17:00.000000','',NULL,96,277,NULL,227),(668,'expired','2026-06-19','2026-06-18 05:53:00.000000','2026-06-18 08:53:00.000000','',NULL,98,282,NULL,234),(669,'issued','2026-06-09','2026-06-07 12:48:00.000000','2026-06-07 15:48:00.000000','',NULL,91,265,222,229),(670,'cancelled','2026-09-22','2026-09-21 12:55:00.000000','2026-09-21 15:55:00.000000','',NULL,99,285,NULL,224),(671,'issued','2026-09-08','2026-09-07 09:55:00.000000','2026-09-07 12:55:00.000000','',NULL,98,282,223,232),(672,'cancelled','2026-06-22','2026-06-21 08:12:00.000000','2026-06-21 11:12:00.000000','',NULL,91,265,NULL,234),(673,'issued','2026-07-06','2026-07-06 10:50:00.000000','2026-07-06 13:50:00.000000','',NULL,88,256,222,229),(674,'expired','2026-10-12','2026-10-12 05:57:00.000000','2026-10-12 08:57:00.000000','',NULL,87,255,NULL,228),(675,'cancelled','2026-09-02','2026-08-30 13:02:00.000000','2026-08-30 16:02:00.000000','',NULL,95,276,NULL,233),(676,'issued','2026-10-13','2026-10-11 10:21:00.000000','2026-10-11 13:21:00.000000','',NULL,99,284,222,225),(677,'issued','2026-09-05','2026-09-03 08:34:00.000000','2026-09-03 11:34:00.000000','',NULL,90,261,222,226),(678,'cancelled','2026-11-17','2026-11-14 13:41:00.000000','2026-11-14 16:41:00.000000','',NULL,84,246,NULL,234),(679,'expired','2026-07-09','2026-07-07 04:11:00.000000','2026-07-07 07:11:00.000000','',NULL,94,273,NULL,226),(680,'issued','2026-06-07','2026-06-05 04:53:00.000000','2026-06-05 07:53:00.000000','',NULL,84,244,223,232),(681,'issued','2026-06-13','2026-06-13 07:08:00.000000','2026-06-13 10:08:00.000000','',NULL,85,247,223,233),(682,'issued','2026-08-13','2026-08-11 08:39:00.000000','2026-08-11 11:39:00.000000','',NULL,96,279,223,225),(683,'cancelled','2026-07-09','2026-07-07 07:53:00.000000','2026-07-07 10:53:00.000000','',NULL,97,280,NULL,232),(684,'issued','2026-08-30','2026-08-29 08:48:00.000000','2026-08-29 11:48:00.000000','',NULL,82,238,223,231),(685,'issued','2026-07-14','2026-07-13 10:20:00.000000','2026-07-13 13:20:00.000000','',NULL,88,257,223,229),(686,'issued','2026-08-05','2026-08-04 13:24:00.000000','2026-08-04 16:24:00.000000','',NULL,96,278,223,229),(687,'issued','2026-07-29','2026-07-29 08:21:00.000000','2026-07-29 11:21:00.000000','',NULL,90,263,223,226),(688,'issued','2026-08-24','2026-08-24 06:35:00.000000','2026-08-24 09:35:00.000000','',NULL,86,251,223,227),(689,'cancelled','2026-11-13','2026-11-11 12:45:00.000000','2026-11-11 15:45:00.000000','',NULL,88,257,NULL,230),(690,'cancelled','2026-06-08','2026-06-07 12:33:00.000000','2026-06-07 15:33:00.000000','',NULL,82,241,NULL,234),(691,'issued','2026-10-05','2026-10-03 04:17:00.000000','2026-10-03 07:17:00.000000','',NULL,91,264,223,230),(692,'issued','2026-07-16','2026-07-16 09:00:00.000000','2026-07-16 12:00:00.000000','',NULL,91,265,222,231),(693,'expired','2026-11-15','2026-11-12 07:50:00.000000','2026-11-12 10:50:00.000000','',NULL,95,275,NULL,229),(694,'issued','2026-06-27','2026-06-27 07:34:00.000000','2026-06-27 10:34:00.000000','',NULL,90,262,222,225),(695,'issued','2026-06-16','2026-06-14 06:45:00.000000','2026-06-14 09:45:00.000000','',NULL,99,285,223,227),(696,'issued','2026-11-09','2026-11-09 08:26:00.000000','2026-11-09 11:26:00.000000','',NULL,89,259,222,225),(697,'issued','2026-08-23','2026-08-20 09:38:00.000000','2026-08-20 12:38:00.000000','',NULL,91,265,223,229),(698,'issued','2026-07-17','2026-07-14 06:01:00.000000','2026-07-14 09:01:00.000000','',NULL,95,274,223,234),(699,'cancelled','2026-08-06','2026-08-06 08:13:00.000000','2026-08-06 11:13:00.000000','',NULL,84,245,NULL,232),(700,'cancelled','2026-06-14','2026-06-12 05:54:00.000000','2026-06-12 08:54:00.000000','',NULL,93,268,NULL,231),(701,'issued','2026-10-29','2026-10-28 12:55:00.000000','2026-10-28 15:55:00.000000','',NULL,91,265,223,226),(702,'expired','2026-07-24','2026-07-21 07:13:00.000000','2026-07-21 10:13:00.000000','',NULL,83,242,NULL,224),(703,'issued','2026-07-16','2026-07-14 06:35:00.000000','2026-07-14 09:35:00.000000','',NULL,89,260,223,235),(704,'issued','2026-10-10','2026-10-09 13:35:00.000000','2026-10-09 16:35:00.000000','',NULL,90,263,222,227),(705,'issued','2026-09-07','2026-09-06 08:52:00.000000','2026-09-06 11:52:00.000000','',NULL,90,263,223,224),(706,'issued','2026-10-04','2026-10-04 06:44:00.000000','2026-10-04 09:44:00.000000','',NULL,92,266,222,231),(707,'expired','2026-11-11','2026-11-09 08:14:00.000000','2026-11-09 11:14:00.000000','',NULL,91,265,NULL,232),(708,'cancelled','2026-10-08','2026-10-08 09:09:00.000000','2026-10-08 12:09:00.000000','',NULL,88,258,NULL,230),(709,'issued','2026-09-12','2026-09-12 09:48:00.000000','2026-09-12 12:48:00.000000','',NULL,82,240,222,233),(710,'issued','2026-10-07','2026-10-04 07:14:00.000000','2026-10-04 10:14:00.000000','',NULL,87,254,223,227),(711,'issued','2026-08-02','2026-07-31 11:54:00.000000','2026-07-31 14:54:00.000000','',NULL,89,260,223,235),(712,'issued','2026-09-23','2026-09-23 07:07:00.000000','2026-09-23 10:07:00.000000','',NULL,93,268,222,225),(713,'issued','2026-09-30','2026-09-29 10:01:00.000000','2026-09-29 13:01:00.000000','',NULL,84,246,223,230),(714,'issued','2026-07-08','2026-07-06 11:56:00.000000','2026-07-06 14:56:00.000000','',NULL,86,249,223,231),(715,'rejected','2026-09-24','2026-09-21 09:29:00.000000','2026-09-21 12:29:00.000000','Дана жөндеуге жіберілді',NULL,83,242,222,232),(716,'expired','2026-10-29','2026-10-27 11:29:00.000000','2026-10-27 14:29:00.000000','',NULL,97,281,NULL,228),(717,'expired','2026-10-27','2026-10-27 13:02:00.000000','2026-10-27 16:02:00.000000','',NULL,94,271,NULL,224),(718,'expired','2026-06-25','2026-06-22 11:39:00.000000','2026-06-22 14:39:00.000000','',NULL,90,262,NULL,234),(719,'issued','2026-11-10','2026-11-10 05:25:00.000000','2026-11-10 08:25:00.000000','',NULL,83,243,223,226),(720,'issued','2026-06-17','2026-06-15 12:07:00.000000','2026-06-15 15:07:00.000000','',NULL,99,286,223,225),(721,'cancelled','2026-09-17','2026-09-15 10:15:00.000000','2026-09-15 13:15:00.000000','',NULL,85,248,NULL,235),(722,'rejected','2026-07-27','2026-07-27 07:49:00.000000','2026-07-27 10:49:00.000000','Дана жөндеуге жіберілді',NULL,88,258,223,226),(723,'issued','2026-11-15','2026-11-12 11:13:00.000000','2026-11-12 14:13:00.000000','',NULL,90,262,223,232),(724,'rejected','2026-07-31','2026-07-29 13:01:00.000000','2026-07-29 16:01:00.000000','Дана жөндеуге жіберілді',NULL,86,251,222,228),(725,'expired','2026-08-14','2026-08-14 07:37:00.000000','2026-08-14 10:37:00.000000','',NULL,98,282,NULL,233),(726,'issued','2026-08-03','2026-08-02 10:00:00.000000','2026-08-02 13:00:00.000000','',NULL,88,256,222,225),(727,'issued','2026-09-11','2026-09-09 09:05:00.000000','2026-09-09 12:05:00.000000','',NULL,94,270,222,232),(728,'expired','2026-07-02','2026-06-29 04:22:00.000000','2026-06-29 07:22:00.000000','',NULL,93,267,NULL,231),(729,'issued','2026-06-05','2026-06-03 11:03:00.000000','2026-06-03 14:03:00.000000','',NULL,98,282,222,234),(730,'cancelled','2026-09-04','2026-09-04 13:41:00.000000','2026-09-04 16:41:00.000000','',NULL,82,239,NULL,224),(731,'cancelled','2026-06-08','2026-06-07 12:37:00.000000','2026-06-07 15:37:00.000000','',NULL,82,239,NULL,232),(732,'issued','2026-08-09','2026-08-08 11:05:00.000000','2026-08-08 14:05:00.000000','',NULL,89,259,222,232),(733,'issued','2026-06-11','2026-06-10 06:10:00.000000','2026-06-10 09:10:00.000000','',NULL,87,253,222,231),(734,'issued','2026-06-04','2026-06-04 06:29:00.000000','2026-06-04 09:29:00.000000','',NULL,94,272,223,228),(735,'issued','2026-07-10','2026-07-07 07:52:00.000000','2026-07-07 10:52:00.000000','',NULL,94,270,223,233),(736,'cancelled','2026-11-19','2026-11-16 10:05:00.000000','2026-11-16 13:05:00.000000','',NULL,88,256,NULL,226),(737,'issued','2026-06-20','2026-06-18 04:41:00.000000','2026-06-18 07:41:00.000000','',NULL,89,260,222,225),(738,'expired','2026-06-24','2026-06-22 13:11:00.000000','2026-06-22 16:11:00.000000','',NULL,96,278,NULL,233),(739,'issued','2026-10-03','2026-10-03 11:37:00.000000','2026-10-03 14:37:00.000000','',NULL,99,285,223,235),(740,'issued','2026-07-18','2026-07-17 05:04:00.000000','2026-07-17 08:04:00.000000','',NULL,90,263,223,234),(741,'cancelled','2026-07-27','2026-07-26 13:18:00.000000','2026-07-26 16:18:00.000000','',NULL,87,254,NULL,224),(742,'cancelled','2026-09-19','2026-09-19 09:28:00.000000','2026-09-19 12:28:00.000000','',NULL,87,253,NULL,225),(743,'cancelled','2026-09-04','2026-09-01 08:28:00.000000','2026-09-01 11:28:00.000000','',NULL,87,254,NULL,235),(744,'issued','2026-06-14','2026-06-13 12:01:00.000000','2026-06-13 15:01:00.000000','',NULL,95,274,223,225),(745,'issued','2026-08-25','2026-08-25 06:51:00.000000','2026-08-25 09:51:00.000000','',NULL,99,285,223,227),(746,'expired','2026-08-09','2026-08-07 07:39:00.000000','2026-08-07 10:39:00.000000','',NULL,90,263,NULL,232),(747,'issued','2026-09-17','2026-09-15 06:32:00.000000','2026-09-15 09:32:00.000000','',NULL,92,266,222,231),(748,'cancelled','2026-06-24','2026-06-21 06:28:00.000000','2026-06-21 09:28:00.000000','',NULL,84,245,NULL,234),(749,'cancelled','2026-06-19','2026-06-17 12:21:00.000000','2026-06-17 15:21:00.000000','',NULL,90,263,NULL,224),(750,'issued','2026-07-11','2026-07-09 08:51:00.000000','2026-07-09 11:51:00.000000','',NULL,99,286,223,232),(751,'issued','2026-08-01','2026-07-30 10:39:00.000000','2026-07-30 13:39:00.000000','',NULL,85,248,223,232),(752,'rejected','2026-09-20','2026-09-17 07:11:00.000000','2026-09-17 10:11:00.000000','Дана жөндеуге жіберілді',NULL,96,277,223,225),(753,'expired','2026-07-08','2026-07-08 07:23:00.000000','2026-07-08 10:23:00.000000','',NULL,88,256,NULL,230),(754,'expired','2026-08-09','2026-08-07 05:29:00.000000','2026-08-07 08:29:00.000000','',NULL,99,284,NULL,227),(755,'issued','2026-11-16','2026-11-16 05:56:00.000000','2026-11-16 08:56:00.000000','',NULL,87,254,222,228),(756,'issued','2026-10-23','2026-10-20 07:55:00.000000','2026-10-20 10:55:00.000000','',NULL,90,261,222,234),(757,'expired','2026-07-26','2026-07-26 11:54:00.000000','2026-07-26 14:54:00.000000','',NULL,82,239,NULL,226),(758,'cancelled','2026-11-11','2026-11-11 11:27:00.000000','2026-11-11 14:27:00.000000','',NULL,94,270,NULL,225),(759,'cancelled','2026-10-23','2026-10-22 04:26:00.000000','2026-10-22 07:26:00.000000','',NULL,82,241,NULL,229),(760,'issued','2026-10-20','2026-10-20 09:10:00.000000','2026-10-20 12:10:00.000000','',NULL,86,250,223,230),(761,'cancelled','2026-09-20','2026-09-20 09:59:00.000000','2026-09-20 12:59:00.000000','',NULL,94,272,NULL,225),(762,'issued','2026-08-29','2026-08-27 10:54:00.000000','2026-08-27 13:54:00.000000','',NULL,90,263,222,228),(763,'issued','2026-06-16','2026-06-13 08:33:00.000000','2026-06-13 11:33:00.000000','',NULL,87,253,223,232),(764,'expired','2026-06-20','2026-06-18 11:10:00.000000','2026-06-18 14:10:00.000000','',NULL,95,275,NULL,227),(765,'rejected','2026-06-15','2026-06-14 07:00:00.000000','2026-06-14 10:00:00.000000','Дана жөндеуге жіберілді',NULL,98,283,223,225),(766,'rejected','2026-08-25','2026-08-22 10:41:00.000000','2026-08-22 13:41:00.000000','Дана жөндеуге жіберілді',NULL,92,266,223,234),(767,'rejected','2026-08-16','2026-08-13 10:48:00.000000','2026-08-13 13:48:00.000000','Дана жөндеуге жіберілді',NULL,90,263,223,225),(768,'issued','2026-08-19','2026-08-17 10:47:00.000000','2026-08-17 13:47:00.000000','',NULL,90,262,223,224),(769,'expired','2026-06-17','2026-06-15 04:55:00.000000','2026-06-15 07:55:00.000000','',NULL,86,252,NULL,224),(770,'issued','2026-09-13','2026-09-11 10:19:00.000000','2026-09-11 13:19:00.000000','',NULL,83,243,222,230),(771,'issued','2026-11-07','2026-11-04 09:59:00.000000','2026-11-04 12:59:00.000000','',NULL,82,239,222,226),(772,'issued','2026-10-18','2026-10-18 05:58:00.000000','2026-10-18 08:58:00.000000','',NULL,83,243,223,227),(773,'issued','2026-08-07','2026-08-04 09:35:00.000000','2026-08-04 12:35:00.000000','',NULL,83,242,222,228),(774,'issued','2026-07-05','2026-07-02 06:38:00.000000','2026-07-02 09:38:00.000000','',NULL,86,251,222,234),(775,'issued','2026-07-27','2026-07-27 06:50:00.000000','2026-07-27 09:50:00.000000','',NULL,99,285,222,231),(776,'issued','2026-07-22','2026-07-21 12:39:00.000000','2026-07-21 15:39:00.000000','',NULL,87,254,223,235),(777,'pending','2026-11-25','2026-11-24 18:15:26.588511',NULL,'',244,84,244,NULL,225),(778,'pending','2026-11-26','2026-11-24 18:15:26.597089',NULL,'',249,86,249,NULL,226),(779,'pending','2026-11-25','2026-11-24 18:15:26.604941',NULL,'',266,92,266,NULL,227),(780,'confirmed','2026-11-25','2026-11-24 18:15:26.612669','2026-11-24 18:15:26.616920','',269,94,269,222,228),(781,'confirmed','2026-11-24','2026-11-24 18:15:26.626685','2026-11-24 18:15:26.629721','',256,88,256,222,229),(782,'issued','2026-11-24','2026-11-24 18:15:26.638841','2026-11-24 18:15:26.646345','',NULL,90,261,222,224),(783,'confirmed','2026-11-27','2026-11-24 18:15:26.661509','2026-11-24 18:15:26.668673','',253,87,253,223,224),(784,'issued','2026-11-24','2026-11-24 18:15:26.682011','2026-11-24 18:15:26.694184','',NULL,96,277,223,230),(785,'issued','2026-11-24','2026-11-24 18:15:26.706238','2026-11-24 18:15:26.715886','',NULL,93,267,223,231),(786,'issued','2026-11-24','2026-11-24 18:15:26.729657','2026-11-24 18:15:26.738696','',NULL,82,238,223,232);
/*!40000 ALTER TABLE `reservations` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `borrowings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `borrowings` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `issued_at` datetime(6) NOT NULL,
  `due_date` date NOT NULL,
  `returned_at` datetime(6) DEFAULT NULL,
  `active_copy_lock` bigint unsigned DEFAULT NULL,
  `copy_id` bigint NOT NULL,
  `issued_by_id` bigint NOT NULL,
  `received_by_id` bigint DEFAULT NULL,
  `user_id` bigint NOT NULL,
  `reservation_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `active_copy_lock` (`active_copy_lock`),
  UNIQUE KEY `reservation_id` (`reservation_id`),
  KEY `borrowings_copy_id_878a5745_fk_book_copies_id` (`copy_id`),
  KEY `borrowings_issued_by_id_c76758c1_fk_users_id` (`issued_by_id`),
  KEY `borrowings_received_by_id_2cc6bc10_fk_users_id` (`received_by_id`),
  KEY `borrowings_user_id_68ab5719_fk_users_id` (`user_id`),
  CONSTRAINT `borrowings_copy_id_878a5745_fk_book_copies_id` FOREIGN KEY (`copy_id`) REFERENCES `book_copies` (`id`),
  CONSTRAINT `borrowings_issued_by_id_c76758c1_fk_users_id` FOREIGN KEY (`issued_by_id`) REFERENCES `users` (`id`),
  CONSTRAINT `borrowings_received_by_id_2cc6bc10_fk_users_id` FOREIGN KEY (`received_by_id`) REFERENCES `users` (`id`),
  CONSTRAINT `borrowings_reservation_id_df4eafb0_fk_reservations_id` FOREIGN KEY (`reservation_id`) REFERENCES `reservations` (`id`),
  CONSTRAINT `borrowings_user_id_68ab5719_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `borrowings_chk_1` CHECK ((`active_copy_lock` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=411 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `borrowings` WRITE;
/*!40000 ALTER TABLE `borrowings` DISABLE KEYS */;
INSERT INTO `borrowings` VALUES (329,'2026-07-15 06:00:00.000000','2026-07-29','2026-07-27 06:00:00.000000',NULL,241,223,223,232,637),(330,'2026-06-29 06:00:00.000000','2026-07-13','2026-07-05 06:00:00.000000',NULL,260,223,223,230,638),(331,'2026-08-17 06:00:00.000000','2026-08-31','2026-08-22 06:00:00.000000',NULL,281,223,223,231,640),(332,'2026-07-01 06:00:00.000000','2026-07-15','2026-07-15 06:00:00.000000',NULL,241,222,222,233,641),(333,'2026-06-07 06:00:00.000000','2026-06-21','2026-06-23 06:00:00.000000',NULL,240,223,223,234,642),(334,'2026-11-13 06:00:00.000000','2026-11-27','2026-11-28 06:00:00.000000',NULL,259,223,223,230,645),(335,'2026-06-24 06:00:00.000000','2026-07-08','2026-07-05 06:00:00.000000',NULL,281,222,222,231,647),(336,'2026-09-21 06:00:00.000000','2026-10-05','2026-10-06 06:00:00.000000',NULL,262,222,222,233,648),(337,'2026-08-12 06:00:00.000000','2026-08-26','2026-08-24 06:00:00.000000',NULL,254,223,223,225,651),(338,'2026-11-11 06:00:00.000000','2026-11-25','2026-11-17 06:00:00.000000',NULL,255,222,222,226,654),(339,'2026-09-11 06:00:00.000000','2026-09-25','2026-09-21 06:00:00.000000',NULL,264,222,222,225,656),(340,'2026-06-10 06:00:00.000000','2026-06-24','2026-06-19 06:00:00.000000',NULL,267,222,222,234,657),(341,'2026-09-15 06:00:00.000000','2026-09-29','2026-09-20 06:00:00.000000',NULL,280,223,223,228,658),(342,'2026-08-31 06:00:00.000000','2026-09-14','2026-09-14 06:00:00.000000',NULL,239,223,223,224,659),(343,'2026-07-30 06:00:00.000000','2026-08-13','2026-08-08 06:00:00.000000',NULL,283,222,222,224,662),(344,'2026-06-11 06:00:00.000000','2026-06-25','2026-06-25 06:00:00.000000',NULL,267,223,223,226,664),(345,'2026-06-09 06:00:00.000000','2026-06-23','2026-06-24 06:00:00.000000',NULL,265,222,222,229,669),(346,'2026-09-08 06:00:00.000000','2026-09-22','2026-09-20 06:00:00.000000',NULL,282,223,223,232,671),(347,'2026-07-06 06:00:00.000000','2026-07-20','2026-07-15 06:00:00.000000',NULL,256,222,222,229,673),(348,'2026-10-13 06:00:00.000000','2026-10-27','2026-10-29 06:00:00.000000',NULL,284,222,222,225,676),(349,'2026-09-05 06:00:00.000000','2026-09-19','2026-09-16 06:00:00.000000',NULL,261,222,222,226,677),(350,'2026-06-07 06:00:00.000000','2026-06-21','2026-06-16 06:00:00.000000',NULL,244,223,223,232,680),(351,'2026-06-13 06:00:00.000000','2026-06-27','2026-06-19 06:00:00.000000',NULL,247,223,223,233,681),(352,'2026-08-13 06:00:00.000000','2026-08-27','2026-08-25 06:00:00.000000',NULL,279,223,223,225,682),(353,'2026-08-30 06:00:00.000000','2026-09-13','2026-09-10 06:00:00.000000',NULL,238,223,223,231,684),(354,'2026-07-14 06:00:00.000000','2026-07-28','2026-07-22 06:00:00.000000',NULL,257,223,223,229,685),(355,'2026-08-05 06:00:00.000000','2026-08-19','2026-08-21 06:00:00.000000',NULL,278,223,223,229,686),(356,'2026-07-29 06:00:00.000000','2026-08-12','2026-08-10 06:00:00.000000',NULL,263,223,223,226,687),(357,'2026-08-24 06:00:00.000000','2026-09-07','2026-09-07 06:00:00.000000',NULL,251,223,223,227,688),(358,'2026-10-05 06:00:00.000000','2026-10-19','2026-10-19 06:00:00.000000',NULL,264,223,223,230,691),(359,'2026-07-16 06:00:00.000000','2026-07-30','2026-07-31 06:00:00.000000',NULL,265,222,222,231,692),(360,'2026-06-27 06:00:00.000000','2026-07-11','2026-07-07 06:00:00.000000',NULL,262,222,222,225,694),(361,'2026-06-16 06:00:00.000000','2026-06-30','2026-07-02 06:00:00.000000',NULL,285,223,223,227,695),(362,'2026-11-09 06:00:00.000000','2026-11-23','2026-11-21 06:00:00.000000',NULL,259,222,222,225,696),(363,'2026-08-23 06:00:00.000000','2026-09-06','2026-09-02 06:00:00.000000',NULL,265,223,223,229,697),(364,'2026-07-17 06:00:00.000000','2026-07-31','2026-07-29 06:00:00.000000',NULL,274,223,223,234,698),(365,'2026-10-29 06:00:00.000000','2026-11-12','2026-11-13 06:00:00.000000',NULL,265,223,223,226,701),(366,'2026-07-16 06:00:00.000000','2026-07-30','2026-07-29 06:00:00.000000',NULL,260,223,223,235,703),(367,'2026-10-10 06:00:00.000000','2026-10-24','2026-10-25 06:00:00.000000',NULL,263,222,222,227,704),(368,'2026-09-07 06:00:00.000000','2026-09-21','2026-09-20 06:00:00.000000',NULL,263,223,223,224,705),(369,'2026-10-04 06:00:00.000000','2026-10-18','2026-10-15 06:00:00.000000',NULL,266,222,222,231,706),(370,'2026-09-12 06:00:00.000000','2026-09-26','2026-09-18 06:00:00.000000',NULL,240,222,222,233,709),(371,'2026-10-07 06:00:00.000000','2026-10-21','2026-10-14 06:00:00.000000',NULL,254,223,223,227,710),(372,'2026-08-02 06:00:00.000000','2026-08-16','2026-08-17 06:00:00.000000',NULL,260,223,223,235,711),(373,'2026-09-23 06:00:00.000000','2026-10-07','2026-09-29 06:00:00.000000',NULL,268,222,222,225,712),(374,'2026-09-30 06:00:00.000000','2026-10-14','2026-10-16 06:00:00.000000',NULL,246,223,223,230,713),(375,'2026-07-08 06:00:00.000000','2026-07-22','2026-07-15 06:00:00.000000',NULL,249,223,223,231,714),(376,'2026-11-10 06:00:00.000000','2026-11-24','2026-11-15 06:00:00.000000',NULL,243,223,223,226,719),(377,'2026-06-17 06:00:00.000000','2026-07-01','2026-06-29 06:00:00.000000',NULL,286,223,223,225,720),(378,'2026-11-15 06:00:00.000000','2026-11-29','2026-11-22 06:00:00.000000',NULL,262,223,223,232,723),(379,'2026-08-03 06:00:00.000000','2026-08-17','2026-08-12 06:00:00.000000',NULL,256,222,222,225,726),(380,'2026-09-11 06:00:00.000000','2026-09-25','2026-09-19 06:00:00.000000',NULL,270,222,222,232,727),(381,'2026-06-05 06:00:00.000000','2026-06-19','2026-06-20 06:00:00.000000',NULL,282,222,222,234,729),(382,'2026-08-09 06:00:00.000000','2026-08-23','2026-08-20 06:00:00.000000',NULL,259,222,222,232,732),(383,'2026-06-11 06:00:00.000000','2026-06-25','2026-06-24 06:00:00.000000',NULL,253,222,222,231,733),(384,'2026-06-04 06:00:00.000000','2026-06-18','2026-06-10 06:00:00.000000',NULL,272,223,223,228,734),(385,'2026-07-10 06:00:00.000000','2026-07-24','2026-07-17 06:00:00.000000',NULL,270,223,223,233,735),(386,'2026-06-20 06:00:00.000000','2026-07-04','2026-07-01 06:00:00.000000',NULL,260,222,222,225,737),(387,'2026-10-03 06:00:00.000000','2026-10-17','2026-10-10 06:00:00.000000',NULL,285,223,223,235,739),(388,'2026-07-18 06:00:00.000000','2026-08-01','2026-07-25 06:00:00.000000',NULL,263,223,223,234,740),(389,'2026-06-14 06:00:00.000000','2026-06-28','2026-06-30 06:00:00.000000',NULL,274,223,223,225,744),(390,'2026-08-25 06:00:00.000000','2026-09-08','2026-09-01 06:00:00.000000',NULL,285,223,223,227,745),(391,'2026-09-17 06:00:00.000000','2026-10-01','2026-09-26 06:00:00.000000',NULL,266,222,222,231,747),(392,'2026-07-11 06:00:00.000000','2026-07-25','2026-07-24 06:00:00.000000',NULL,286,223,223,232,750),(393,'2026-08-01 06:00:00.000000','2026-08-15','2026-08-11 06:00:00.000000',NULL,248,223,223,232,751),(394,'2026-11-16 06:00:00.000000','2026-11-30','2026-11-28 06:00:00.000000',NULL,254,222,222,228,755),(395,'2026-10-23 06:00:00.000000','2026-11-06','2026-10-29 06:00:00.000000',NULL,261,222,222,234,756),(396,'2026-10-20 06:00:00.000000','2026-11-03','2026-10-29 06:00:00.000000',NULL,250,223,223,230,760),(397,'2026-08-29 06:00:00.000000','2026-09-12','2026-09-11 06:00:00.000000',NULL,263,222,222,228,762),(398,'2026-06-16 06:00:00.000000','2026-06-30','2026-07-02 06:00:00.000000',NULL,253,223,223,232,763),(399,'2026-08-19 06:00:00.000000','2026-09-02','2026-08-24 06:00:00.000000',NULL,262,223,223,224,768),(400,'2026-09-13 06:00:00.000000','2026-09-27','2026-09-21 06:00:00.000000',NULL,243,222,222,230,770),(401,'2026-11-07 06:00:00.000000','2026-11-21','2026-11-16 06:00:00.000000',NULL,239,222,222,226,771),(402,'2026-10-18 06:00:00.000000','2026-11-01','2026-10-23 06:00:00.000000',NULL,243,223,223,227,772),(403,'2026-08-07 06:00:00.000000','2026-08-21','2026-08-18 06:00:00.000000',NULL,242,222,222,228,773),(404,'2026-07-05 06:00:00.000000','2026-07-19','2026-07-17 06:00:00.000000',NULL,251,222,222,234,774),(405,'2026-07-27 06:00:00.000000','2026-08-10','2026-08-03 06:00:00.000000',NULL,285,222,222,231,775),(406,'2026-07-22 06:00:00.000000','2026-08-05','2026-07-29 06:00:00.000000',NULL,254,223,223,235,776),(407,'2026-11-24 18:15:26.648338','2026-12-08',NULL,261,261,222,NULL,224,782),(408,'2026-11-08 18:15:26.697975','2026-11-22',NULL,277,277,223,NULL,230,784),(409,'2026-11-11 18:15:26.720075','2026-11-25',NULL,267,267,223,NULL,231,785),(410,'2026-11-19 18:15:26.742474','2026-12-03',NULL,238,238,223,NULL,232,786);
/*!40000 ALTER TABLE `borrowings` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `kind` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `message` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_read` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `borrowing_id` bigint DEFAULT NULL,
  `user_id` bigint NOT NULL,
  `reservation_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_notif_user_read` (`user_id`,`is_read`),
  KEY `notifications_borrowing_id_c21a8029_fk_borrowings_id` (`borrowing_id`),
  KEY `notifications_reservation_id_00203fb8_fk_reservations_id` (`reservation_id`),
  CONSTRAINT `notifications_borrowing_id_c21a8029_fk_borrowings_id` FOREIGN KEY (`borrowing_id`) REFERENCES `borrowings` (`id`),
  CONSTRAINT `notifications_reservation_id_00203fb8_fk_reservations_id` FOREIGN KEY (`reservation_id`) REFERENCES `reservations` (`id`),
  CONSTRAINT `notifications_user_id_468e288d_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=156 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
INSERT INTO `notifications` VALUES (133,'reservation_created','«Clean Code» кітабына брондау жасалды (дана INV-0084-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.589366',NULL,225,777),(134,'reservation_created','«Database System Concepts» кітабына брондау жасалды (дана INV-0086-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.598084',NULL,226,778),(135,'reservation_created','«Deep Learning» кітабына брондау жасалды (дана INV-0092-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.605632',NULL,227,779),(136,'reservation_created','«Calculus» кітабына брондау жасалды (дана INV-0094-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.613636',NULL,228,780),(137,'reservation_confirmed','«Calculus» брондауы расталды. Кітапты 25.11.2026 күні абонементтен алыңыз (дана INV-0094-001, сөре Ж-14).',0,'2026-11-24 18:15:26.618437',NULL,228,780),(138,'reservation_created','«Software Engineering» кітабына брондау жасалды (дана INV-0088-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.627396',NULL,229,781),(139,'reservation_confirmed','«Software Engineering» брондауы расталды. Кітапты 24.11.2026 күні абонементтен алыңыз (дана INV-0088-001, сөре В-18).',0,'2026-11-24 18:15:26.630921',NULL,229,781),(140,'reservation_created','«Introduction to Algorithms» кітабына брондау жасалды (дана INV-0090-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.639685',NULL,224,782),(141,'reservation_confirmed','«Introduction to Algorithms» брондауы расталды. Кітапты 24.11.2026 күні абонементтен алыңыз (дана INV-0090-001, сөре Г-12).',0,'2026-11-24 18:15:26.642947',NULL,224,782),(142,'book_issued','«Introduction to Algorithms» берілді. Қайтару мерзімі: 08.12.2026.',0,'2026-11-24 18:15:26.649237',407,224,NULL),(143,'reservation_created','«Fundamentals of Database Systems» кітабына брондау жасалды (дана INV-0087-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.663265',NULL,224,783),(144,'reservation_confirmed','«Fundamentals of Database Systems» брондауы расталды. Кітапты 27.11.2026 күні абонементтен алыңыз (дана INV-0087-001, сөре Б-12).',0,'2026-11-24 18:15:26.670805',NULL,224,783),(145,'reservation_created','«Principles of Economics» кітабына брондау жасалды (дана INV-0096-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.683670',NULL,230,784),(146,'reservation_confirmed','«Principles of Economics» брондауы расталды. Кітапты 24.11.2026 күні абонементтен алыңыз (дана INV-0096-001, сөре З-16).',0,'2026-11-24 18:15:26.690194',NULL,230,784),(147,'book_issued','«Principles of Economics» берілді. Қайтару мерзімі: 08.12.2026.',0,'2026-11-24 18:15:26.697233',408,230,NULL),(148,'reservation_created','«Computer Networks» кітабына брондау жасалды (дана INV-0093-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.707331',NULL,231,785),(149,'reservation_confirmed','«Computer Networks» брондауы расталды. Кітапты 24.11.2026 күні абонементтен алыңыз (дана INV-0093-001, сөре Е-16).',0,'2026-11-24 18:15:26.711844',NULL,231,785),(150,'book_issued','«Computer Networks» берілді. Қайтару мерзімі: 08.12.2026.',0,'2026-11-24 18:15:26.718905',409,231,NULL),(151,'reservation_created','«Python Crash Course» кітабына брондау жасалды (дана INV-0082-001). Кітапханашының растауын күтіңіз.',0,'2026-11-24 18:15:26.730671',NULL,232,786),(152,'reservation_confirmed','«Python Crash Course» брондауы расталды. Кітапты 24.11.2026 күні абонементтен алыңыз (дана INV-0082-001, сөре А-4).',0,'2026-11-24 18:15:26.735041',NULL,232,786),(153,'book_issued','«Python Crash Course» берілді. Қайтару мерзімі: 08.12.2026.',0,'2026-11-24 18:15:26.741564',410,232,NULL),(154,'pickup_reminder','Ескерту: «Calculus» кітабын ертең (25.11.2026) алу қажет, әйтпесе брондау жойылады.',0,'2026-11-24 18:15:26.748814',NULL,228,780),(155,'due_reminder','Ескерту: «Computer Networks» кітабын ертең (25.11.2026) қайтару қажет.',0,'2026-11-24 18:15:26.752985',409,231,NULL);
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
