// Quality gates of the coding harness: formatting, static analysis, architecture tests, locked dependencies.
import net.ltgt.gradle.errorprone.errorprone
import org.gradle.api.tasks.testing.logging.TestExceptionFormat
import org.gradle.api.tasks.testing.logging.TestLogEvent

plugins {
    java
    id("com.diffplug.spotless")
    id("net.ltgt.errorprone")
}

repositories { mavenCentral() }

dependencies {
    errorprone("com.google.errorprone:error_prone_core:2.54.0")
    testImplementation("com.tngtech.archunit:archunit-junit5:1.5.1")
}

spotless {
    java {
        target("src/*/java/**/*.java")
        palantirJavaFormat("2.103.0")
    }
}

tasks.withType<JavaCompile>().configureEach {
    // Warnings fail the build, or they pile up unread. Suppress one in the code, with a reason, if it is wrong.
    options.compilerArgs.addAll(listOf("-Xlint:all,-processing,-serial,-classfile", "-Werror"))
    options.errorprone.disableWarningsInGeneratedCode = true
    options.errorprone.disable("RefactorSwitch") // style only, no bug behind it
}

tasks.withType<Test>().configureEach {
    testLogging {
        // Shown even with --quiet, so that ./check says which test failed and why
        quiet {
            events(TestLogEvent.FAILED)
            exceptionFormat = TestExceptionFormat.FULL
            showStackTraces = false
        }
    }
}

// gradle.lockfile makes builds repeatable and gives the vulnerability scan the exact versions.
// After changing a dependency: ./gradlew dependencies --write-locks
dependencyLocking {
    lockAllConfigurations()
    lockMode = LockMode.STRICT
}
