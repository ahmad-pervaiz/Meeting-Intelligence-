allprojects {
    repositories {
        google()
        mavenCentral()
    }
}

val newBuildDir: Directory =
    rootProject.layout.buildDirectory
        .dir("../../build")
        .get()
rootProject.layout.buildDirectory.value(newBuildDir)

subprojects {
    val newSubprojectBuildDir: Directory = newBuildDir.dir(project.name)
    project.layout.buildDirectory.value(newSubprojectBuildDir)
}
subprojects {
    // flutter_plugin_android_lifecycle 2.0.33+ bakes compileSdk 36 into its
    // AAR metadata and demands every consumer compile against 36. Plugins
    // like file_picker/audioplayers still hard-code compileSdk 34 in their
    // own build.gradle. Patch each subproject at plugin-application time
    // (before it evaluates) so Gradle sees a self-consistent compile
    // target of 36 across the whole tree.
    plugins.withId("com.android.library") {
        extensions.configure<com.android.build.gradle.LibraryExtension>("android") {
            compileSdkVersion(36)
        }
    }
    plugins.withId("com.android.application") {
        extensions.configure<com.android.build.gradle.AppExtension>("android") {
            compileSdkVersion(36)
        }
    }
    project.evaluationDependsOn(":app")
}

tasks.register<Delete>("clean") {
    delete(rootProject.layout.buildDirectory)
}
