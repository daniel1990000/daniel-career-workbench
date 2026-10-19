CREATE TABLE `career_heads` (
	`user_id` text PRIMARY KEY NOT NULL,
	`revision` integer DEFAULT 0 NOT NULL
);
--> statement-breakpoint
CREATE TABLE `career_history` (
	`user_id` text NOT NULL,
	`revision` integer NOT NULL,
	`kind` text NOT NULL,
	`id` text NOT NULL,
	`data` text,
	`deleted` integer NOT NULL,
	`at` text NOT NULL,
	PRIMARY KEY(`user_id`, `revision`, `kind`, `id`)
);
--> statement-breakpoint
CREATE TABLE `career_operations` (
	`user_id` text NOT NULL,
	`operation_id` text NOT NULL,
	`body_hash` text NOT NULL,
	`base_revision` integer NOT NULL,
	`result_revision` integer NOT NULL,
	`applied` integer DEFAULT 0 NOT NULL,
	`at` text NOT NULL,
	PRIMARY KEY(`user_id`, `operation_id`)
);
--> statement-breakpoint
CREATE TABLE `career_records` (
	`user_id` text NOT NULL,
	`kind` text NOT NULL,
	`id` text NOT NULL,
	`revision` integer NOT NULL,
	`data` text,
	`deleted` integer DEFAULT 0 NOT NULL,
	`updated_at` text NOT NULL,
	PRIMARY KEY(`user_id`, `kind`, `id`)
);
