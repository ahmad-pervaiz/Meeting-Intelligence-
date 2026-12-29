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
    project.evaluationDependsOn(":app")
}

// flutter_plugin_android_lifecycle 2.0.33+ bakes compileSdk 36 into its AAR
// metadata and demands every consumer compile against 36. Flutter plugins
// (file_picker, audioplayers, ...) still ship build.gradles that hard-code
// compileSdk 34. projectsEvaluated runs after every subproject's own
// android {} block has set its value, so this is the last word before AAR
// metadata is verified.
gradle.projectsEvaluated {
    allprojects {
        val androidExt = extensions.findByName("android")
        if (androidExt is com.android.build.gradle.BaseExtension) {
            androidExt.compileSdkVersion(36)
        }
    }
}

tasks.register<Delete>("clean") {
    delete(rootProject.layout.buildDirectory)
}
