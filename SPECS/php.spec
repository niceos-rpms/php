Name:           php
Version:        8.4.20
Release:        1%{?dist}
Summary:        General-purpose scripting language especially suited to web development
Summary(ru):    Язык программирования общего назначения, широко используемый для веб-разработки
License:        PHP-3.01
URL:            https://github.com/php/php-src
Source0:        https://www.php.net/distributions/php-%{version}.tar.xz
Source1:        php-fpm.service
Source2:        httpd.sysusers
Source7:        php-fpm.logrotate
Source13:       nginx-fpm.conf
Source14:       nginx-php.conf

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  bison >= 3.0.0
# BuildRequires:  re2c >= 1.2
BuildRequires:  curl-devel >= 7.29.0
BuildRequires:  freetype-devel >= 2.8
BuildRequires:  gmp-devel >= 5.0.0
BuildRequires:  icu-devel >= 50.1
BuildRequires:  libargon2-devel >= 20171227
BuildRequires:  libjpeg-turbo-devel
BuildRequires:  libpng-devel >= 1.6.0
BuildRequires:  libxml2-devel >= 2.9.0
BuildRequires:  libxslt-devel >= 1.1.28
BuildRequires:  libzip-devel >= 1.11.4
BuildRequires:  oniguruma-devel >= 6.9.4
BuildRequires:  openldap-devel >= 2.4.0
BuildRequires:  pcre2-devel
BuildRequires:  sqlite-devel >= 3.7.15
BuildRequires:  systemd-devel
BuildRequires:  tidy-html5-devel
BuildRequires:  zlib-devel >= 1.2.0

%description
PHP is a general-purpose scripting language especially suited to web
development. It can be embedded into HTML and used for dynamic web pages. PHP
has a large ecosystem of extensions for databases, image processing, and more.

%description -l ru
PHP — язык программирования общего назначения, особенно хорошо подходящий для
веб-разработки. Может быть встроен в HTML и использоваться для динамических
веб-страниц. Имеет множество расширений для БД, изображений и т. д.

%package        devel
Summary:        Development files for PHP
Summary(ru):    Файлы разработки для PHP
Requires:       %{name} = %{version}-%{release}

%description -n %{name}-devel
Header files and tools for developing and building PHP extensions.

%description -l ru -n %{name}-devel
Заголовочные файлы и инструменты для разработки и сборки расширений PHP.

%package        -n php-fpm
Summary:        FastCGI Process Manager for PHP
Summary(ru):    FastCGI Process Manager для PHP
Requires:       %{name} = %{version}-%{release}
Requires:       systemd
# RU: Даём sysusers файл, чтобы на чистой системе создать apache:apache.
# EN: Provide sysusers file to create apache:apache on fresh installs.
Requires(pre):  systemd
Provides:       php-fpm(%{version})

%description -n php-fpm
PHP-FPM is a FastCGI process manager for use with web servers such as nginx or
httpd. It ships with a systemd unit, logrotate configuration and default
configuration templates.

%description -l ru -n php-fpm
PHP-FPM — менеджер процессов FastCGI для связки с веб-серверами (nginx, httpd).
Включает unit systemd, logrotate и дефолт-конфиги.

%prep
%autosetup -n php-%{version} -p1

%build
export PHP_BUILD_PROVIDER="NiceSOFT https://niceos.ru"
export PHP_BUILD_COMPILER="$(%{__cc} --version | head -n1)"
export PHP_BUILD_ARCH="%{_arch}"

%configure \
    --prefix=%{_prefix} \
    --sysconfdir=%{_sysconfdir} \
    --localstatedir=%{_localstatedir} \
    --datadir=%{_datadir} \
    --with-config-file-path=%{_sysconfdir} \
    --with-config-file-scan-dir=%{_sysconfdir}/php.d \
    --enable-cli \
    --enable-fpm \
    --with-fpm-user=apache \
    --with-fpm-group=apache \
    --with-openssl \
    --with-zlib \
    --with-curl \
    --with-zip \
    --with-pcre-jit \
    --enable-bcmath \
    --with-bz2 \
    --enable-calendar \
    --enable-dba=shared \
    --with-gdbm \
    --enable-inifile \
    --enable-flatfile \
    --enable-exif \
    --enable-ftp \
    --enable-gd \
    --with-jpeg \
    --with-freetype \
    --with-gettext \
    --with-gmp \
    --with-ldap \
    --with-ldap-sasl \
    --enable-mbstring \
    --with-mysqli=mysqlnd \
    --with-mysql-sock=/var/run/mysqld/mysqld.sock \
    --with-unixODBC=%{_prefix} \
    --enable-pcntl \
    --with-pdo-mysql \
    --with-pdo-odbc=unixODBC,%{_prefix} \
    --with-pdo-pgsql \
    --without-pdo-sqlite \
    --with-pgsql \
    --with-pspell \
    --with-readline \
    --enable-sockets \
    --with-tidy \
    --with-xsl \
    --with-iconv

%make_build

%install
%make_install INSTALL_ROOT=%{buildroot}

# RU: php.ini — production по умолчанию.
# EN: Install php.ini-production as the default php.ini.
install -d %{buildroot}%{_sysconfdir}/
install -m 0644 php.ini-production %{buildroot}%{_sysconfdir}/php.ini

sed -i 's@php/includes"@&\ninclude_path = ".:/usr/lib/php"@' \
    %{buildroot}%{_sysconfdir}/php.ini

# RU: Примеры FPM кладём как .default и отнесём к подпакету php-fpm.
# EN: Install FPM example configs as .default and ship them in php-fpm.
if [ -f %{buildroot}%{_sysconfdir}/php-fpm.conf ]; then
    install -Dpm 0644 %{buildroot}%{_sysconfdir}/php-fpm.conf %{buildroot}%{_sysconfdir}/php-fpm.conf.default
    rm -f %{buildroot}%{_sysconfdir}/php-fpm.conf
fi
if [ -f %{buildroot}%{_sysconfdir}/php-fpm.d/www.conf ]; then
    install -Dpm 0644 %{buildroot}%{_sysconfdir}/php-fpm.d/www.conf %{buildroot}%{_sysconfdir}/php-fpm.d/www.conf.default
    rm -f %{buildroot}%{_sysconfdir}/php-fpm.d/www.conf
fi

# RU: Systemd unit и logrotate — в подпакет php-fpm.
# EN: systemd unit and logrotate configuration belong to php-fpm.
install -Dpm 0644 %{SOURCE1} %{buildroot}%{_unitdir}/php-fpm.service
install -d %{buildroot}%{_sysconfdir}/logrotate.d
install -m 0644 %{SOURCE7} %{buildroot}%{_sysconfdir}/logrotate.d/php-fpm

# RU: sysusers — в подпакет php-fpm.
# EN: sysusers file for php-fpm.
install -Dp -m 0644 %{SOURCE2} %{buildroot}%{_sysusersdir}/httpd.sysusers.conf

# RU: Документация FPM (status.html) — в подпакет php-fpm.
# EN: FPM docs (status.html) go to php-fpm.
install -d %{buildroot}%{_datadir}/fpm
if [ -f sapi/fpm/status.html ]; then
    install -m 0644 sapi/fpm/status.html %{buildroot}%{_datadir}/fpm/status.html
fi

# RU: Примеры nginx (как конфиги; тоже в php-fpm).
# EN: nginx example configuration snippets (ship in php-fpm).
install -Dp -m 0644 %{SOURCE13} %{buildroot}%{_sysconfdir}/nginx/conf.d/php-fpm.conf || :
install -Dp -m 0644 %{SOURCE14} %{buildroot}%{_sysconfdir}/nginx/default.d/php.conf || :

%{_fixperms} %{buildroot}/*

%pre -n php-fpm
%sysusers_create_compat %{_sysusersdir}/httpd.sysusers.conf

%post -n php-fpm
%systemd_post php-fpm.service

%preun -n php-fpm
%systemd_preun php-fpm.service

%postun -n php-fpm
%systemd_postun_with_restart php-fpm.service

%files
%license LICENSE
%doc README.md NEWS UPGRADING
%{_bindir}/php
%{_bindir}/phpize
%{_bindir}/php-config
%{_bindir}/php-cgi
%{_bindir}/phar*
%{_bindir}/phpdbg*
%{_libdir}/extensions/no-debug-non-zts-*/*
%{_mandir}/man1/*
%config(noreplace) %{_sysconfdir}/php.ini

%files devel
%{_includedir}/php
%{_libdir}/build

%files -n php-fpm
%{_sbindir}/php-fpm
%{_unitdir}/php-fpm.service
%config(noreplace) %{_sysconfdir}/logrotate.d/php-fpm
%config(noreplace) %{_sysconfdir}/php-fpm.conf.default
%config(noreplace) %{_sysconfdir}/php-fpm.d/www.conf.default
%{_sysusersdir}/httpd.sysusers.conf
%{_datadir}/fpm/status.html
# RU: При необходимости можно закомментировать.
# EN: Can be commented out if not desired.
%config(noreplace) %{_sysconfdir}/nginx/conf.d/php-fpm.conf
%config(noreplace) %{_sysconfdir}/nginx/default.d/php.conf
%{_mandir}/man8/*

%changelog
* Thu Apr 30 2026 NiceOS Team <support@niceos.ru> - 8.4.20-1
- EN: Update PHP to version 8.4.20
- RU: Обновление PHP до версии 8.4.20


* Mon Jan 12 2026 NiceOS Team <niceos@ncsgp.ru> - 8.4.11-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
