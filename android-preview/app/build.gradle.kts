plugins { id("com.android.application") }
android {
 namespace = "dev.billu.preview"
 compileSdk = 36
 defaultConfig { applicationId = "dev.billu.preview"; minSdk = 26; targetSdk = 36; versionCode = 1; versionName = "0.1" }
 androidResources { noCompress += listOf("glb") }
}

