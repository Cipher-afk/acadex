--
-- PostgreSQL database dump
--

\restrict lCxmWUgF82GUNypFPfAkDQ029fQrjrBBDr6YCTrC9KFeRhrz7dfbySx00YeJp38

-- Dumped from database version 15.17 (Debian 15.17-1.pgdg13+1)
-- Dumped by pg_dump version 15.17 (Debian 15.17-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


ALTER TABLE public.alembic_version OWNER TO postgres;

--
-- Name: marketer; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.marketer (
    telegram_id character varying NOT NULL,
    username character varying NOT NULL,
    password character varying NOT NULL,
    amount_paid integer NOT NULL,
    subscribed boolean NOT NULL,
    university character varying DEFAULT 'FUO'::character varying,
    barred boolean DEFAULT false
);


ALTER TABLE public.marketer OWNER TO postgres;

--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    telegram_id character varying NOT NULL,
    user_id character varying NOT NULL,
    is_paid boolean DEFAULT false,
    level integer NOT NULL,
    expiry date,
    referrer character varying
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.alembic_version (version_num) FROM stdin;
b5f7dfeae4a1
\.


--
-- Data for Name: marketer; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.marketer (telegram_id, username, password, amount_paid, subscribed, university, barred) FROM stdin;
7928624104	Cipher	$argon2id$v=19$m=65536,t=3,p=4$xNj7f2+tFcK4t5byfs9ZKw$kz5VNXj8xRGpDGg0quGjo4MHmyBXRjvfdhPApkDJ2oc	0	f	FUO	f
5330504778	B	$argon2id$v=19$m=65536,t=3,p=4$xvgfA+CcE8KY8947Z0zpXQ$WCplZ6TfaoRYE//cqC/79x5hcOOro1VHunZ8aAJ3nd8	0	f	FUO	f
8368937102	Addyboi	$argon2id$v=19$m=65536,t=3,p=4$gRBCKOWcs7ZWKiUEgJAyhg$wAClf6esSpT/kU1CEgwDB6Q6XqDL6hgDP+0bddq5a+U	0	f	FUO	f
7871443684	Amangala	$argon2id$v=19$m=65536,t=3,p=4$y3nvnZPy/h/jfI8xhjDmnA$vfab9AzEq/g3UFMrqYxiIbPQjtE/ZeQF/BJ+bO9yCPE	0	f	FUO	f
5912058864	urinrinke11	$argon2id$v=19$m=65536,t=3,p=4$v3eOcc7ZOydkTImxVmotZQ$sTuWL7ARcsVkxRd+CI+rEnjUMjNBvSSmdF4BvwfoRBU	0	f	FUO	f
7475786453	Mkingsense	$argon2id$v=19$m=65536,t=3,p=4$+5+Tcg6hdI7RuhcCYIwxRg$U+Yikr3vVStkodd12rtstA02xicwax5v5QqjpNjzqZA	0	f	FUO	f
6903927533	Ralphoracle63	$argon2id$v=19$m=65536,t=3,p=4$xdib836vdQ4BYExJCcHY2w$pLRT0dPLtlXGNUlpzGvmAbtK6T1rSfbb4bWEEGgx28A	0	f	FUO	f
7973361517	sonofdoumoyo	$argon2id$v=19$m=65536,t=3,p=4$SInxXitFCGHMudc651wrhQ$eQNIuXEuOAibIxckIymlHGj+YSHNIEPbNgQ9lqSMISk	0	f	FUO	f
wa:104299656929489	Móndays	$argon2id$v=19$m=65536,t=3,p=4$Q+gdI4RwTmltrTXGOKe0Ng$fF7RO+pBe+buC3hbhKmuuRA8MAIA3Ycuzz2XQmpQ4nc	0	f	FUO	f
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (telegram_id, user_id, is_paid, level, expiry, referrer) FROM stdin;
603697634	Peremoboere.eyedekeme	f	300	2026-10-16	\N
6812949758	deborah.adefemi	f	200	2026-10-16	\N
8737692862	marvellous.ndianabasi	f	200	2026-10-17	\N
7352060440	ayamaman.johnnie	f	100	2026-10-17	\N
6960784154	joy.edwin	f	300	2026-10-17	\N
7142613083	marvel.dienagha	f	300	2026-10-19	\N
5067071298	Faith.barile	f	300	2026-10-22	\N
8736003518	Promise.nwokeiwu	t	100	2026-10-25	\N
6592231722	olaguazibe.obein	f	200	2026-10-25	\N
7102268195	david.stephen	f	100	2027-05-07	Cipher
8781330937	oyindeinmone.court	f	300	2026-10-25	\N
6256444116	rejoice.alabo	f	300	2026-10-25	\N
7542179790	Kelvin.agonoh	f	7	2026-10-25	\N
7936016523	gede.john	f	300	2026-10-26	\N
5319301010	ogheneteguono.igoru	f	500	2027-04-26	\N
8825856307	favourtamuno	f	100	2027-05-07	\N
1966820494	John.gede	t	300	2026-10-26	\N
wa:185710225137691	tamunomiebaka.belema	t	400	2027-04-30	B
6299600067	david.sonlo	t	100	2026-10-26	\N
6903927533	dorcas.benson1	f	100	2027-05-07	Ralphoracle63
8710513612	Solomon	f	300	2026-10-26	\N
5332904327	godson.enoya	t	200	2026-10-26	\N
6939476006	Olavourkere.edighotu	t	100	2026-10-26	\N
6844319332	Gibson.ayawei	f	300	2026-10-27	\N
5274907729	Louis.oguname	t	6	2026-10-28	\N
8071264858	daniel.stephen2	f	200	2026-10-29	\N
8368937102	david.ogbara	f	200	2027-04-30	B
6323004754	Ekpakanumu.Wapaebiama	t	100	2026-10-26	\N
5571024854	Paul.agama	f	300	2026-12-03	\N
8625068141	tamarapreye.akanyo1	f	100	2026-12-03	\N
6939896602	Samuel. Simple	f	300	2026-12-03	\N
7719177970	godspower.okadu	f	300	2026-12-03	\N
7112142863	Micheal.olanrewaju	t	300	2026-10-20	\N
7475407252	Precious.jonathan1	t	300	2026-11-12	\N
7647451975	Prosper.Tom-isele	f	100	2026-12-03	\N
5685508702	/download_results	f	200	2026-12-03	\N
8293672510	woyengikuro.binalayefa	f	300	2026-12-03	\N
6873269025	bright.brown	f	400	2026-12-03	\N
5662162911	Ezekiel.allison	f	200	2026-12-03	\N
7128052016	blessing.amakiri	f	400	2026-12-03	\N
6938713778	Believe Adezor	f	300	2026-12-03	\N
8557003864	Victor.ojo	f	300	2026-12-03	\N
6957097563	joshua.igburu	t	300	2026-12-03	\N
1307189717	triumph.emmanuel	t	200	2026-12-03	\N
5330504778	tamunomiebaka.belema	t	400	2027-04-30	B
5233545484	/download_results	t	400	2026-12-03	\N
7905865775	Jephthah Jane	f	300	2027-05-02	\N
7476392426	eke	f	100	2026-12-04	\N
6887731188	Precious.amon	f	100	2026-12-04	\N
6385978967	woyengimiesindou.ogiri	t	100	2026-12-04	\N
7531622585	Tarimobowei.Shellowei	f	300	2026-12-04	\N
7138442080	Emmanuel.patrick	f	200	2026-12-04	\N
7861351286	Promise.bright	f	300	2027-05-03	Cipher
8704574937	steve.ebioti	f	400	2027-05-04	Cipher
6046973878	olajuwon.aturu	t	300	2026-12-04	\N
6851804058	kudos.also	f	400	2027-05-04	Cipher
8485748052	douye.humphrey	f	300	2026-12-06	\N
5050380486	cross.akpotu	t	300	2026-12-03	\N
7347212147	sharon.ese	f	400	2027-05-04	\N
6465984646	Caleb.ifeji	f	600	2027-04-06	\N
7159380434	godgift.fakuma	f	400	2027-05-04	Cipher
7130722245	nimi.duomoyo	f	400	2027-05-07	Cipher
6938534381	ebiyebode.asemota	f	400	2027-04-20	\N
8043673543	Ogheneyole.john	f	300	2027-04-20	\N
7523246596	Daniel.prince	f	200	2027-04-20	\N
7179954973	soibifa-a . biobele	f	300	2027-04-20	\N
8653353656	destiny.gbenebro	f	400	2027-04-21	\N
6214702998	Prince.tautua	f	400	2027-04-21	\N
1257193700	kudos.ajao	f	400	2027-05-04	\N
5009575015	godbless.adesefuobo	t	400	2027-04-21	\N
9108470420	Kenechukwu.Chima	f	300	2027-04-20	\N
8784511958	amachreesamuel8@gmail.com	f	200	2027-04-24	\N
8842446589	nzemirian66@gmail.com	f	200	2027-04-26	\N
7871443684	elijah.amangala	t	400	2027-05-04	Cipher
8935536446	kudos.aja	f	400	2027-05-05	Cipher
7205948830	kudos.ajao	f	400	2027-05-05	Cipher
5911956261	kudos.ajao	f	400	2027-05-05	Cipher
7313021862	jaja.dick	f	400	2027-05-05	Cipher
7973361517	nimi.doumoyo	f	400	2026-10-18	\N
8318158505	deborah.awulabah 12345a	f	200	2027-05-05	\N
8523986097	ebiyebode.asemota	f	400	2027-05-11	\N
6790753424	success.amadi	f	100	2027-05-06	\N
8031055104	daniel.john1	f	400	2027-05-06	\N
8041492054	ebieteli.martins	t	100	2027-03-11	\N
6385931348	Assurance.isaiah	f	300	2027-05-06	\N
5909423430	major.awolowo	f	400	2027-05-06	\N
5912058864	kudos.ajao	f	400	2027-05-07	urinrinke11
wa:92780705632500	kudos.ajao	f	400	2027-05-11	Cipher
8998488769	FUO/25/CSI/32320	f	100	2027-05-07	Cipher
7928624104	david.stephen	f	100	2026-10-16	\N
wa:58283343786012	nimi.doumoyo	f	400	2027-05-09	\N
wa:7486564229372	Deaver	f	4	2027-05-10	\N
wa:110187402797252	tarimobowei.shellowei	f	400	2027-05-10	\N
wa:68552677679345	shadrack.seibokuro	f	300	2027-05-10	sonofdoumoyo
wa:6219884396751	destin.ogili	f	300	2027-05-10	Cipher
8442828514	miracle.onyejiuwa	f	100	2027-05-11	\N
7159901817	wolfie.sterling	f	300	2027-05-11	\N
wa:49367025221795	dorcas.benson	f	100	2027-05-12	\N
wa:209882821206067	Francis.akari	f	400	2027-05-09	Cipher
wa:262307108126858	awara.sarah\n876543	f	300	2027-05-13	\N
wa:165094885441768	eminence.nwachukwu	f	200	2027-05-12	\N
\.


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: marketer marketer_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.marketer
    ADD CONSTRAINT marketer_pkey PRIMARY KEY (telegram_id);


--
-- Name: marketer marketer_username_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.marketer
    ADD CONSTRAINT marketer_username_key UNIQUE (username);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (telegram_id);


--
-- Name: users users_referrer_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_referrer_fkey FOREIGN KEY (referrer) REFERENCES public.marketer(username);


--
-- PostgreSQL database dump complete
--

\unrestrict lCxmWUgF82GUNypFPfAkDQ029fQrjrBBDr6YCTrC9KFeRhrz7dfbySx00YeJp38

