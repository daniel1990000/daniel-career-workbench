CREATE TABLE `career_discovery_aliases` (
	`user_id` text NOT NULL,
	`alias` text NOT NULL,
	`item_key` text NOT NULL,
	PRIMARY KEY(`user_id`, `alias`)
);
--> statement-breakpoint
CREATE TABLE `career_discovery_evidence` (
	`user_id` text NOT NULL,
	`id` text NOT NULL,
	`item_key` text NOT NULL,
	`captured_at` text NOT NULL,
	`data` text NOT NULL,
	PRIMARY KEY(`user_id`, `id`)
);
--> statement-breakpoint
CREATE TABLE `career_discovery_health` (
	`user_id` text NOT NULL,
	`source_id` text NOT NULL,
	`checked_at` text NOT NULL,
	`data` text NOT NULL,
	PRIMARY KEY(`user_id`, `source_id`)
);
--> statement-breakpoint
CREATE TABLE `career_discovery_items` (
	`user_id` text NOT NULL,
	`item_key` text NOT NULL,
	`state` text NOT NULL,
	`first_seen` text NOT NULL,
	PRIMARY KEY(`user_id`, `item_key`)
);
--> statement-breakpoint
CREATE TABLE `career_discovery_runs` (
	`user_id` text NOT NULL,
	`id` text NOT NULL,
	`body_hash` text NOT NULL,
	`completed_at` text NOT NULL,
	`data` text NOT NULL,
	PRIMARY KEY(`user_id`, `id`)
);
--> statement-breakpoint
CREATE TABLE `career_discovery_sources` (
	`user_id` text NOT NULL,
	`id` text NOT NULL,
	`data` text NOT NULL,
	PRIMARY KEY(`user_id`, `id`)
);
