[app]

# (str) Title of your application
title = Python Farm

# (str) Package name
package.name = pythonfarm

# (str) Package domain (needed for android/ios packaging)
package.domain = org.learnpython

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,spec

# (list) List of inclusions using pattern matching
#source.include_patterns = assets/*,images/*.png

# (list) Source files to exclude (let empty to not exclude anything)
#source.exclude_exts = spec

# (list) List of directory to exclude (let empty to not exclude anything)
#source.exclude_patterns = license,build,*.pyc,__pycache__,.git,*.apk

# (str) Application versioning (method 1)
version = 1.0.0

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy

# (str) Custom source folders for requirements
# Sets custom source for any requirements with recipes
# requirements.source = mydict

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/data/icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = landscape

# (list) List of service to declare
#services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT2_TO_PY

#
# OSX Specific
#

# (str) Copyright for the application
#osx.copyright = Copyright (c) 2026 Your Name

# (str) Name of the certificate to use for signing
#osx.codesign.identity = Developer ID Application: Your Name (XXXXXXXX)

# (str) Display name of the application
#osx.display_name = Python Farm

#
# Android specific
#

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 1

# (string) Presplash background color (for android toolchain)
android.presplash_color = #0F141A

# (string) Presplash animation using Lottie format
# see https://github.com/kivy/kivy/blob/master/tools/packaging/android/presplash_lottie.md
#android.presplash_lottie = %(source.dir)s/data/presplash.json

# (list) Permissions
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# (int) Target Android API, should be as high as possible.
android.api = 34

# (int) Minimum API your APK / AAB will support.
android.minapi = 21

# (int) Android SDK version to use
android.sdk = 34

# (str) Android NDK version to use
android.ndk = 25b

# (int) Android NDK API to use. This is the minimum API your app will support, it should usually match android.minapi.
android.ndk_api = 21

# (str) Build tools version to use (fixes "Aidl not found" errors)
android.build_tools = 34.0.0

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = True

# (str) Android NDK directory (if empty, it will be automatically downloaded.)
#android.ndk_path =

# (str) Android SDK directory (if empty, it will be automatically downloaded.)
#android.sdk_path =

# (str) ANT directory (if empty, it will be automatically downloaded.)
#android.ant_path =

# (bool) If True, then skip trying to update the Android sdk
# This can be useful to avoid excess Internet downloads or save time
# when an update is due and you just want to test/build your package
# android.skip_update = False

# (bool) If True, then automatically accept SDK license agreements. This is intended for automation only. If set to False,
# the default, you will be shown the license when first running buildozer.
android.accept_sdk_license = True

# (bool) If True, then skip trying to update the Android sdk
# This prevents buildozer from trying to auto-upgrade build-tools/platforms
android.skip_update = False

# (str) Android entry point, default is ok for Kivy-based app
#android.entrypoint = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements Android Activity
#android.activity_class_name = org.kivy.android.PythonActivity

# (str) Extra xml to write directly inside the <manifest> element of AndroidManifest.xml
# use that to provide a custom filename for the theme
#android.extra_manifest_xml =

# (str) Extra xml to write directly inside the <manifest><application> tag of AndroidManifest.xml
#android.extra_application_xml =

# (str) Full name including package path of the Java class that implements PythonService
#android.service_class_name = org.kivy.android.PythonService

# (str) Android app theme, default is ok for Kivy-based app
android.apptheme = "@android:style/Theme.NoTitleBar.Fullscreen"

# (list) Pattern to whitelist for the whole project
#android.whitelist =

# (str) Path to a custom whitelist file
#android.whitelist_src =

# (str) Path to a custom blacklist file
#android.blacklist_src =

# (list) List of Java .jar files to add to the libs so that pyjnius can access
# their classes. Don't add jars that you do not need, since extra jars can slow
# down the build process. Allows wildcards matching, e.g.
# android.add_jars = foo.jar,bar.jar,path/to/more/*.jar
#android.add_jars =

# (list) List of Java files to add to the android project (can be java or a
# directory containing the files)
#android.add_src =

# (list) Android AAR archives to add
#android.add_aars =

# (list) Gradle dependencies to add
#android.gradle_dependencies =

# (bool) Enable AndroidX support
android.enable_androidx = True

# (list) Add Android compile options
#android.compile_options =

# (list) Gradle repositories to add
#android.gradle_repositories =

# (list) Python modules to include (useful for modules not available on pypi)
#android.pymodules =

# (list) List of Java classes to add to the dexed classes
#android.add_activities =

# (list) List of services to include
#android.add_services =

# (list) List of Python modules to include in the service
#android.service_pymodules =

# (list) List of files to include in the service
#android.service_files =

# (bool) Use Gradle instead of buildozer's own build system
android.use_gradle = True

# (str) Gradle build file to use
#android.gradle_build_file =

# (str) Gradle properties file to use
android.gradle_properties_file = gradle.properties

# (list) List of files to include in the app assets
#android.assets =

# (bool) Include the whole source directory in the app assets
android.include_source = True

# (list) List of files to exclude from the app assets
android.exclude_assets = *.pyc,__pycache__,*.git,*.spec,build,bin,*.apk,*.aab

# (str) Specify the architecture to build for (armeabi-v7a, arm64-v8a, x86, x86_64)
# arm64-v8a is required for Google Play Store
android.archs = arm64-v8a

# (str) Specify the Python build variant to use (release, debug)
android.python_variant = debug

#
# Python for Android (p4a) specific
#

# (str) python-for-android URL to use for checkout
#p4a.url = https://github.com/kivy/python-for-android

# (str) python-for-android branch to use for checkout
p4a.branch = master

# (bool) If True, then skip trying to update the p4a checkout
#p4a.skip_update = False

# (str) python-for-android git clone directory (if empty, it will be cloned into buildozer's directory)
#p4a.source_dir =

# (str) The directory in which python-for-android should look for recipes
#p4a.recipe_dir =

# (str) The directory in which python-for-android should look for build tools
#p4a.tool_dir =

# (str) python-for-android hook to use for custom build steps
#p4a.hook =

# (str) python-for-android bootstrap to use for the project
p4a.bootstrap = sdl2

# (int) port number to specify an explicit --port= p4a argument (eg for bootstrap flask)
#p4a.port =

# (list) Pass extra arguments to p4a
# p4a.extra_args = --build-tools-version=34.0.0

#
# iOS specific
#

# (str) Path to a custom info.plist file
#ios.info_plist =

# (str) Path to a custom xcodebuild file
#ios.xcodebuild =

# (str) Name of the certificate to use for signing the debug version
#ios.codesign.debug = iPhone Developer

# (str) Name of the certificate to use for signing the release version
#ios.codesign.release = iPhone Distribution

# (str) Bundle identifier for the debug version
#ios.bundle_identifier.debug =

# (str) Bundle identifier for the release version
#ios.bundle_identifier.release =

#
# Buildozer
#

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (bool) Display warning if buildozer is run as root (default is False)
warn_on_root = False

# (str) Path to build artifact storage, absolute or relative to spec file
#build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .ipa) storage
#bin_dir = ./bin

# (str) Profile to use for build (default, debug, release)
profile = debug

# (bool) Whether to build aab (Android App Bundle) instead of apk
# android.build_aab = True