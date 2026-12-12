#!/usr/bin/env python
"""
build_course_dataset.py — a hand-written Android + Kotlin "course".

This is teaching material in question/answer form: a student asks, a good
teacher explains in plain prose, often with a small snippet. It is what makes
Anya answer "what have you learned about coding?" with real explanations
instead of a wall of code.

    python build_course_dataset.py --out dataset\\course.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import random

random.seed(3)

C = []  # (question, answer)


def q(question: str, answer: str):
    C.append((question.strip(), answer.strip()))


# --------------------------------------------------------------------------- #
# Kotlin language
# --------------------------------------------------------------------------- #
q("What is Kotlin and why is it used for Android?",
  "Kotlin is a modern, statically typed language that runs on the JVM (and can also "
  "compile to native code and JavaScript). Google made it the preferred language for "
  "Android in 2019. Compared with Java it is more concise, has built-in null safety, "
  "supports coroutines for easy async code, and adds features like data classes, "
  "extension functions and lambdas. It is fully interoperable with Java, so an Android "
  "project can mix both.")

q("What is the difference between val and var in Kotlin?",
  "`val` declares a read-only reference — you can assign it once and never reassign it, "
  "like `final` in Java. `var` is a mutable reference that can be reassigned. Prefer "
  "`val` everywhere; reach for `var` only when the value genuinely changes. Note that "
  "`val` does not make the *object* immutable, only the reference — a `val` list can "
  "still be a MutableList.")

q("How does Kotlin handle null safety?",
  "Types are non-nullable by default, so `var name: String = null` will not compile. "
  "If a value can be null you mark it with `?`: `var name: String? = null`. To use it "
  "you must handle the null case with `?.` (safe call), `?:` (Elvis operator for a "
  "default), `!!` (force-unwrap — throws if null, avoid it) or an explicit null check. "
  "This moves a common class of crashes from runtime to compile time.")

q("Explain the Kotlin Elvis operator with an example.",
  "The Elvis operator `?:` returns the left side if it is not null, otherwise the right "
  "side. It is the idiomatic way to supply a fallback:\n\n"
  "```kotlin\nval displayName = user.nickname ?: user.email ?: \"Guest\"\n```\n\n"
  "It pairs nicely with safe calls: `user?.address?.city ?: \"Unknown\"`.")

q("What are Kotlin data classes?",
  "A data class is a class whose main purpose is holding data. Writing `data class User(val id: Int, val name: String)` "
  "makes the compiler generate `equals()`, `hashCode()`, `toString()`, a `copy()` "
  "function and `componentN()` functions for destructuring. That removes a lot of "
  "boilerplate you would otherwise hand-write in Java. Data classes must have at least "
  "one constructor parameter, and only those parameters participate in the generated "
  "methods.")

q("What is a sealed class and when should I use it?",
  "A sealed class restricts which classes can inherit from it — all subclasses must be "
  "declared in the same package/module. This lets the compiler check that a `when` "
  "expression covers every case, which is perfect for modelling results:\n\n"
  "```kotlin\nsealed interface UiState {\n    object Loading : UiState\n    data class Success(val items: List<Item>) : UiState\n    data class Error(val message: String) : UiState\n}\n```\n\n"
  "Use it instead of an enum when the cases carry different data.")

q("What are Kotlin extension functions?",
  "An extension function adds a new function to a type without inheriting from it or "
  "modifying it. `fun String.shout() = uppercase() + \"!\"` lets you call "
  "`\"hi\".shout()`. Extensions are resolved statically, so they cannot override "
  "member functions or access private members. They are extremely common in Android — "
  "for example `Context.toast(\"hi\")` or `View.visible()`.")

q("Explain Kotlin scope functions: let, run, with, apply, also.",
  "They all run a block on an object, but differ in what `it`/`this` refers to and what "
  "they return.\n\n"
  "- `let` — object is `it`, returns the block result. Great for null checks: `user?.let { render(it) }`.\n"
  "- `run` — object is `this`, returns the block result. Good for a block of setup + result.\n"
  "- `with` — object is `this`, returns the block result; used when you already have the object.\n"
  "- `apply` — object is `this`, returns the object itself. Ideal for configuring a builder: `Intent().apply { action = X }`.\n"
  "- `also` — object is `it`, returns the object itself. Good for side effects like logging.\n\n"
  "Rule of thumb: `apply`/`also` when you want the same object back, `let`/`run`/`with` "
  "when you want a new value.")

q("What is a higher-order function in Kotlin?",
  "A function that takes another function as a parameter, returns one, or both. "
  "`fun repeatTwice(block: () -> Unit) { block(); block() }` is one. They are the "
  "foundation of Kotlin's collection operations — `map`, `filter`, `forEach`, `fold` — "
  "and of Compose, where UI is described by composable function calls.")

q("What is the difference between List and MutableList in Kotlin?",
  "`List` is a read-only view; you can read elements but not add or remove them. "
  "`MutableList` extends it with `add`, `remove`, `clear` and index assignment. The "
  "read-only interface is a design choice, not true immutability — the underlying "
  "object may still be mutable, but callers cannot change it through this reference.")

q("What is a lambda in Kotlin and what is the 'it' parameter?",
  "A lambda is an anonymous function written in braces: `{ x -> x * 2 }`. When a lambda "
  "takes exactly one parameter, Kotlin names it `it` automatically so you can write "
  "`list.map { it.name }`. Use `it` for short, obvious lambdas and an explicit name "
  "when it aids readability.")

q("How do I write a `when` expression in Kotlin?",
  "`when` is a switch on steroids — it matches values, ranges, types, and even arbitrary "
  "conditions:\n\n"
  "```kotlin\nval label = when (score) {\n    in 90..100 -> \"A\"\n    0 -> \"zero\"\n    else -> \"other\"\n}\n```\n\n"
  "When used as an expression it must be exhaustive. On a sealed class the compiler "
  "forces you to handle every subclass — a big safety win.")

q("What are Kotlin coroutines in simple terms?",
  "Coroutines let you write asynchronous code that reads like normal sequential code. "
  "Instead of callbacks you mark a function `suspend`, then call it from a coroutine "
  "scope. The runtime suspends the function at suspension points without blocking a "
  "thread, so you can `delay` or wait for network/database work and still keep the UI "
  "smooth. Under the hood the compiler turns each suspend function into a state "
  "machine.")

q("What is the difference between launch and async in Kotlin coroutines?",
  "Both start a coroutine inside a scope. `launch` returns a `Job` and is for "
  "fire-and-forget work whose result you do not need. `async` returns a `Deferred<T>` "
  "and is for work that produces a value; you call `.await()` to get it. Use `async` "
  "when you want to run two things in parallel and combine their results.")

q("What do Dispatchers.Main, IO and Default mean?",
  "They decide which thread pool a coroutine runs on. `Dispatchers.Main` is the Android "
  "UI thread — always switch back here before touching views or Compose state. "
  "`Dispatchers.IO` is tuned for blocking I/O like disk or network. `Dispatchers.Default` "
  "is for CPU-heavy work such as sorting or parsing. Always inject or choose the right "
  "dispatcher rather than hard-coding `Main`.")

q("What is a StateFlow and how is it different from LiveData?",
  "Both are observable data holders. `StateFlow` is a Kotlin coroutines type: it always "
  "has a current value, is hot, and you collect it in a coroutine with "
  "`collect { }` (or `collectAsStateWithLifecycle()` in Compose). `LiveData` is "
  "Android-specific, lifecycle-aware by default and observed with an `Observer`. New "
  "Compose code generally prefers `StateFlow` plus `collectAsStateWithLifecycle`.")

q("What is a suspend function?",
  "A function marked `suspend` that can pause and resume without blocking its thread. "
  "You can only call it from another suspend function or from a coroutine builder such "
  "as `launch` or `async`. Typical examples are `delay(1000)`, a Retrofit call, or a "
  "Room query. Suspension is cooperative: the coroutine gives up its thread instead of "
  "parking it, so thousands of them can run on a handful of threads.")

q("What are Kotlin generics and why use them?",
  "Generics let a class or function work with any type while keeping type safety. "
  "`fun <T> List<T>.second(): T = this[1]` returns the element type you put in. They "
  "avoid casting and prevent mistakes at compile time. Kotlin adds variance "
  "(`out`/`in`) and a reified modifier so you can inspect the type inside an inline "
  "function.")

q("What is the difference between an interface and an abstract class in Kotlin?",
  "An interface describes behaviour a class can implement — a class can implement many "
  "interfaces. An abstract class can hold state and constructors and a class can extend "
  "only one. Use an interface to model a capability (`Repository`, `ClickListener`) and "
  "an abstract class when subclasses must share real state or constructor logic.")

q("What does the companion object do in Kotlin?",
  "It holds members that belong to the class rather than to an instance — Kotlin's "
  "replacement for Java's `static`. `class Config { companion object { const val API = \"...\" } }` "
  "lets you write `Config.API`. Only one companion object is allowed per class, and it "
  "can implement an interface or be given a name.")

q("How do I use string templates in Kotlin?",
  "Put a `$` before a variable or `${...}` around an expression inside a string: "
  "`\"Hello $name, you have ${items.size} items\"`. It replaces Java-style "
  "concatenation and is much easier to read. Use `${}` whenever you need a property "
  "or a calculation.")

q("What is the safe call operator `?.` in Kotlin?",
  "`?.` calls a member only if the receiver is not null, otherwise the whole expression "
  "is null: `user?.address?.city`. Chaining safe calls lets you walk a nullable graph "
  "without nested if-checks. Combine it with `?:` to provide a default value.")

q("What are Kotlin ranges and how do I loop with them?",
  "A range is written with `..` or `until`: `1..10`, `0 until size`, or `10 downTo 1`. "
  "You can loop (`for (i in 1..10)`), test membership (`if (x in 1..10)`), and iterate "
  "with a step (`1..10 step 2`). `until` excludes the end, which is handy for indices.")

q("Explain `by lazy` in Kotlin.",
  "`by lazy { ... }` initialises a property the first time it is read and caches the "
  "result. It is thread-safe by default and is perfect for expensive objects that may "
  "never be needed, such as a database or an HTTP client: "
  "`private val api by lazy { Retrofit.Builder()...build() }`.")

q("What is the difference between `==` and `===` in Kotlin?",
  "`==` calls `equals()` and compares values (structural equality), which is what you "
  "almost always want. `===` compares references to see whether two variables point at "
  "the same object. For data classes `==` is generated for you.")

# --------------------------------------------------------------------------- #
# Android platform
# --------------------------------------------------------------------------- #
q("Explain the Android Activity lifecycle.",
  "An Activity moves through `onCreate` (set up UI, restore state) → `onStart` (now "
  "visible) → `onResume` (interactive) → `onPause` → `onStop` (no longer visible) → "
  "`onDestroy`. `onRestart` runs if the user comes back. Configure it in `onCreate` and "
  "release heavy resources in `onStop`. Rotation or a theme change can destroy and "
  "recreate the Activity, so keep UI state in a ViewModel or `SavedStateHandle` rather "
  "than in the Activity itself.")

q("What is the difference between an Activity and a Fragment?",
  "An Activity is a single, focused screen that the system can launch; a Fragment is a "
  "reusable piece of UI that lives inside an Activity or another Fragment and has its "
  "own lifecycle. Fragments let you build flexible, multi-pane layouts "
  "(list + detail on a tablet) that reuse the same code. In Compose-only apps you often "
  "skip Fragments entirely and navigate between composable destinations.")

q("What is an Intent and how do I pass data with it?",
  "An Intent is a message describing an action. An *explicit* Intent names the exact "
  "component to start (`Intent(this, DetailActivity::class.java)`); an *implicit* Intent "
  "describes an action the system resolves (`ACTION_VIEW` on a URL). Attach small "
  "values with `putExtra(\"id\", 42)` and read them with "
  "`intent.getIntExtra(\"id\", -1)`. Pass an ID and reload from the database rather "
  "than passing large objects.")

q("What is the AndroidManifest.xml for?",
  "It is the app's declaration file: it lists permissions, the application and its "
  "components (activities, services, receivers, providers), the minimum and target SDK "
  "levels, hardware features, and deep-link intent filters. The system reads it before "
  "your code runs, so anything the platform must know about your app lives there.")

q("How do runtime permissions work in Android?",
  "Dangerous permissions such as camera or location must be requested while the app is "
  "running. Declare them in the manifest, then call "
  "`registerForActivityResult(RequestPermission())` and launch it. The dialog returns "
  "whether the user granted access; always handle the denied case gracefully with a "
  "fallback or an explanation. On Android 13+ even notifications need a runtime grant.")

q("What is a ViewModel and why use one?",
  "A ViewModel holds and exposes UI state and survives configuration changes such as "
  "rotation, so the user does not lose data. It should not hold references to "
  "Activities, Fragments or Views — that leaks memory. Communicate with it through "
  "observable state (`StateFlow` or `LiveData`) and let the UI collect that state. "
  "Use `viewModelScope` for coroutines so work is cancelled when the ViewModel clears.")

q("How do I get a ViewModel in Compose?",
  "Use `viewModel()` from `androidx.lifecycle:lifecycle-viewmodel-compose`:\n\n"
  "```kotlin\nval vm: HomeViewModel = viewModel()\nval state by vm.uiState.collectAsStateWithLifecycle()\n```\n\n"
  "For simple screens that do not need a factory you can rely on the default provider; "
  "when the ViewModel needs constructor dependencies, supply a `ViewModelProvider.Factory` "
  "or let Hilt/Koin inject it.")

q("What is the difference between ViewBinding and findViewById?",
  "ViewBinding generates a type-safe class per layout, so `binding.textTitle` replaces "
  "`findViewById<TextView>(R.id.textTitle)`. It removes the risk of a wrong ID or a bad "
  "cast and is null-safe for views marked optional. Enable it in Gradle with "
  "`buildFeatures { viewBinding = true }`; DataBinding is the heavier sibling that also "
  "supports expressions in XML.")

q("How does RecyclerView work?",
  "A RecyclerView shows a long list efficiently by reusing a small pool of item views. "
  "You supply an `Adapter` that creates each row (`onCreateViewHolder`), binds data to a "
  "recycled row (`onBindViewHolder`) and reports the item count. A `LayoutManager` "
  "decides the arrangement (linear, grid, staggered). Because views are recycled, all "
  "state must be set in `onBindViewHolder` every time. In Compose, `LazyColumn` replaces "
  "it.")

q("What is Room and how do I use it?",
  "Room is a SQLite wrapper with compile-time checked queries. You annotate an `@Entity` "
  "data class for the table, a `@Dao` interface for `@Query`, `@Insert`, `@Update`, "
  "`@Delete`, and an `@Database` abstract class that ties them together. It returns "
  "`Flow` or `suspend` functions so it works naturally with coroutines, and it verifies "
  "your SQL at build time instead of crashing at runtime.")

q("What is Retrofit and how does it work with Kotlin coroutines?",
  "Retrofit turns a Kotlin interface into an HTTP client. You describe endpoints with "
  "annotations:\n\n"
  "```kotlin\ninterface Api {\n    @GET(\"users/{id}\")\n    suspend fun user(@Path(\"id\") id: Int): User\n}\n```\n\n"
  "Retrofit generates the implementation; with a `suspend` function the call runs off "
  "the main thread and returns the parsed object (via a converter such as Moshi or "
  "kotlinx.serialization). Use it inside a repository and expose the result as a Flow "
  "to the ViewModel.")

q("What is WorkManager for?",
  "WorkManager schedules deferrable, guaranteed background work that should survive app "
  "restarts — syncing data, uploading logs, periodic cleanup. You describe the task in "
  "a `Worker`, add constraints such as 'only on Wi-Fi' or 'only while charging', and "
  "enqueue it with a unique name and optional backoff. For immediate work tied to the "
  "UI use a coroutine instead; WorkManager is for work that must not be lost.")

q("How does navigation work in a modern Android app?",
  "Older apps use the Navigation component with a `nav_graph.xml` and a `NavController`. "
  "Compose apps use `androidx.navigation:navigation-compose`, declaring string routes "
  "and switching on them:\n\n"
  "```kotlin\nNavHost(nav, startDestination = \"home\") {\n    composable(\"home\") { HomeScreen(onOpen = { nav.navigate(\"detail/$it\") }) }\n    composable(\"detail/{id}\") { entry -> DetailScreen(entry.arguments?.getString(\"id\")) }\n}\n```\n\n"
  "Arguments are passed in the route and read from the back-stack entry.")

q("What is dependency injection and why use Hilt?",
  "Dependency injection means a class receives its collaborators instead of creating "
  "them itself, which makes code testable and decoupled. Hilt is Google's DI library "
  "built on Dagger: you annotate `@HiltAndroidApp` on the Application, `@Inject` "
  "constructors, and provide interfaces with `@Module`/`@Provides`. It generates all the "
  "wiring at compile time, so there is no reflection cost. Koin is a lighter, "
  "runtime-based alternative.")

q("How do I store small settings in Android?",
  "Use DataStore. `Preferences DataStore` stores key/value pairs and replaces the old "
  "`SharedPreferences`, exposing a `Flow` so changes are observable and it is safe from "
  "main-thread disk I/O. For structured objects use `Proto DataStore` with a defined "
  "schema. For user files use internal storage; for large media use external storage "
  "with scoped storage rules.")

q("What is the difference between `dp` and `sp` and `px`?",
  "`dp` is a density-independent pixel — the same physical size across screens, used "
  "for widths, heights and margins. `sp` is a scale-independent pixel that also honours "
  "the user's font-size setting, so use it for text. `px` is a raw physical pixel and is "
  "almost never used in layout code because it does not adapt to density.")

q("How do I build a simple Android screen in Jetpack Compose?",
  "A screen is a `@Composable` function. Wrap content in a layout such as `Column` or "
  "`Scaffold`, hold state with `remember { mutableStateOf(...) }`, and pass data down as "
  "parameters:\n\n"
  "```kotlin\n@Composable\nfun Counter() {\n    var count by remember { mutableStateOf(0) }\n    Column(Modifier.padding(16.dp)) {\n        Text(\"Count: $count\")\n        Button(onClick = { count++ }) { Text(\"Add\") }\n    }\n}\n```\n\n"
  "Compose re-runs the function whenever the state it reads changes.")

# --------------------------------------------------------------------------- #
# Jetpack Compose
# --------------------------------------------------------------------------- #
q("What is a @Composable function?",
  "A function annotated `@Composable` describes a piece of UI. Compose calls it to "
  "produce the UI tree, and calls it again whenever the state it reads changes. It "
  "should be a pure mapping from state to UI, take data as parameters, and emit "
  "elements like `Text`, `Column` or other composables — it should not return a view "
  "like the old View system.")

q("How does recomposition work in Compose?",
  "When state a composable reads changes, Compose schedules that composable (and only "
  "the affected parts) to run again and updates the screen. Compose keeps a record of "
  "which composables read which state. Smart recomposition means only the smallest "
  "scope that used the changed value re-executes, which is why you should keep state "
  "reads as local as possible.")

q("What is state hoisting in Compose?",
  "Moving state up out of a composable so its parent owns it, and passing the value down "
  "with a callback to change it — the 'state down, events up' pattern. A stateless "
  "`Counter(count: Int, onIncrement: () -> Unit)` is easier to test, preview and reuse "
  "than one that hides its state. Hoist to the lowest common parent that needs it.")

q("What is the difference between remember and rememberSaveable?",
  "`remember` keeps a value across recompositions but loses it when the composable "
  "leaves the composition or the process/Activity is recreated (for example on "
  "rotation). `rememberSaveable` additionally stores the value in the saved-instance "
  "state bundle so it survives rotation and process death, as long as the value can be "
  "put in a Bundle. Use `rememberSaveable` for user input you cannot afford to lose.")

q("Why is `mutableStateOf` used with `by` in Compose?",
  "`var count by remember { mutableStateOf(0) }` uses the `getValue`/`setValue` operator "
  "conventions so you can read and write `count` like an ordinary variable. Under the "
  "hood `count` is a `MutableState<Int>` whose reads are tracked by Compose, so writing "
  "to it triggers recomposition of the composables that read it.")

q("How do I show a scrolling list in Compose?",
  "Use `LazyColumn` (or `LazyRow` / `LazyVerticalGrid`). It only composes the items "
  "that are visible, so it stays fast for large data sets:\n\n"
  "```kotlin\nLazyColumn {\n    items(users, key = { it.id }) {\n        UserRow(it)\n    }\n}\n```\n\n"
  "Always give a `key` so Compose can track items correctly when the list changes.")

q("What is a Modifier in Compose?",
  "A Modifier is an ordered, immutable description of how a composable should be "
  "decorated or laid out — padding, size, background, click handling, scrolling and "
  "more. They chain: `Modifier.fillMaxWidth().padding(16.dp).clickable { }`. Order "
  "matters: `padding` before `background` leaves the background outside the padding, "
  "the reverse paints it inside.")

q("How do side effects work in Compose?",
  "`LaunchedEffect(key)` runs a suspend block when it enters the composition and "
  "restarts it when `key` changes — ideal for loading data or collecting a Flow. "
  "`DisposableEffect(key)` gives you a cleanup block for things like registering a "
  "listener. `SideEffect` runs after every successful recomposition, and "
  "`rememberCoroutineScope()` gives you a scope tied to the composable's lifetime.")

q("What is `derivedStateOf` used for?",
  "It computes a value derived from other state and only notifies readers when the "
  "*result* changes. That avoids needless recomposition — for example recomputing "
  "whether a list is scrolled to the top from a scroll position that changes on every "
  "frame. Use it sparingly; simple expressions do not need it.")

q("How do I theme a Compose app?",
  "Wrap your content in `MaterialTheme` with a `colorScheme`, `typography` and `shapes`, "
  "usually generated by Material 3. Colours are then read with `MaterialTheme.colorScheme` "
  "instead of hard-coded values, which makes dark mode and dynamic colour automatic. "
  "Material 3 also supports dynamic colour from the user's wallpaper on Android 12+.")

q("How do I write a Compose preview?",
  "Annotate a composable with `@Preview` and give it sample data, then use the Split or "
  "Design view in Android Studio. Add `showBackground = true` and a `widthDp` to see "
  "realistic framing, and create several previews for states like loading, empty and "
  "error. Previews are stripped from release builds.")

q("How do I test Compose UI?",
  "Use the Compose test rule and semantics-based finders, which mirror how a user "
  "sees the screen:\n\n"
  "```kotlin\ncomposeTestRule.setContent { App() }\ncomposeTestRule.onNodeWithText(\"Add\").performClick()\ncomposeTestRule.onNodeWithText(\"Count: 1\").assertIsDisplayed()\n```\n\n"
  "Because composables are stateless and take data as parameters, you can test them "
  "with plain input values and no emulator UI plumbing.")

q("What is a CompositionLocal?",
  "A way to pass a value implicitly down the composition tree without threading it "
  "through every composable signature — for example the current `MaterialTheme` or "
  "`LocalContext`. Provide a value with `CompositionLocalProvider(LocalFoo provides x)`. "
  "Use it for genuinely cross-cutting concerns; ordinary parameters are clearer for "
  "everything else.")

# --------------------------------------------------------------------------- #
# Architecture, quality, build
# --------------------------------------------------------------------------- #
q("What is MVVM and why is it common on Android?",
  "Model-View-ViewModel splits the app into data/model layers, a ViewModel that holds "
  "UI state and business logic, and a View (Activity, Fragment or Compose screen) that "
  "only renders state and forwards events. The ViewModel survives rotation, has no "
  "reference to the View, and is easy to unit-test, which is why it is the default "
  "recommendation in modern Android.")

q("What is a repository in Android architecture?",
  "A repository is the single place that decides where data comes from — network, "
  "database or cache — and exposes a clean API to the rest of the app (usually `Flow` "
  "or `suspend` functions). ViewModels depend on the repository interface, not on "
  "Retrofit or Room directly, so the data source can change or be faked in tests.")

q("What does unidirectional data flow mean?",
  "State flows down from a single source of truth and events flow up. The UI never "
  "mutates state directly; it sends events (like `onItemClick(id)`) to the ViewModel, "
  "which updates state, which re-renders the UI. This makes the UI a predictable "
  "function of state and removes whole classes of bugs caused by two places editing "
  "the same thing.")

q("How should I handle errors in a Kotlin Android app?",
  "Do not let exceptions escape into the UI thread. Prefer returning explicit results — "
  "a sealed `Result<T>` with `Success`/`Failure`, or `runCatching` — so the ViewModel "
  "can turn a failure into an error state the screen can render. Keep `try/catch` close "
  "to the I/O that can fail, log with a real logger, and never swallow an error "
  "silently. Avoid `!!`, which turns a null into a crash.")

q("What is the difference between a Unit test and an instrumented test?",
  "A unit test runs on the JVM with no Android device — fast, and where most of your "
  "logic tests belong (ViewModels, repositories with fakes). An instrumented test runs "
  "on a device or emulator and can touch the real Android framework, Room database or "
  "Compose UI. Put them in `src/test` and `src/androidTest` respectively.")

q("How do I make network code testable?",
  "Depend on an interface rather than a concrete client, and inject the dispatcher and "
  "the API so tests can substitute fakes and control timing. In tests use "
  "`kotlinx-coroutines-test` with `runTest` and a `StandardTestDispatcher` so "
  "`delay` is virtual and tests finish instantly. MockWebServer is useful when you want "
  "to exercise the real parsing layer.")

q("What is Gradle and what is a build.gradle.kts file?",
  "Gradle is the build system Android uses. `build.gradle.kts` declares plugins, the "
  "compile/target SDK, dependencies, build variants and build features "
  "(like Compose or ViewBinding). Settings live in `settings.gradle.kts`, shared "
  "versions are often centralised in a version catalog "
  "(`gradle/libs.versions.toml`), and the Gradle wrapper pins the version so every "
  "machine builds identically.")

q("How do I add a dependency in Kotlin DSL Gradle?",
  "Add it to the module's `build.gradle.kts`:\n\n"
  "```kotlin\ndependencies {\n    implementation(\"androidx.lifecycle:lifecycle-viewmodel-compose:2.8.0\")\n    testImplementation(\"junit:junit:4.13.2\")\n}\n```\n\n"
  "`implementation` keeps it private to the module, `api` exports it to modules that "
  "depend on you. With a version catalog you write `implementation(libs.lifecycle.viewmodel)`.")

q("What is ProGuard/R8 and when should I worry about it?",
  "R8 shrinks and obfuscates your code for release builds, removing unused classes and "
  "renaming the rest. Libraries that use reflection need keep rules in "
  "`proguard-rules.pro`, otherwise they break in release while working in debug. Always "
  "test a `release` build, not just `debug`, before shipping.")

q("How do I debug an Android app effectively?",
  "Reproduce the problem reliably first, then narrow it down: read the stack trace and "
  "the first `Caused by`, add breakpoints or log the state, and check the Android "
  "Studio Logcat filtered by your package. For UI issues inspect the layout with the "
  "Layout Inspector; for performance use the Profiler. Coroutines and recomposition "
  "problems usually show up as doing blocking work on the main thread — look for that "
  "first.")

# --------------------------------------------------------------------------- #
# Emulator front-end domain (this project's focus)
# --------------------------------------------------------------------------- #
q("What is an emulator front-end and how does it relate to Android?",
  "An emulator front-end is the app that lists your games, downloads artwork, shows "
  "system themes and then launches a separate emulator binary with the right arguments. "
  "Cocoon, Daijishou and similar apps are Android front-ends: the Android app is the UI "
  "and launcher, and the emulator (RetroArch, Dolphin and so on) does the actual "
  "emulation.")

q("What does a platform definition JSON look like in an emulator front-end?",
  "A platform record describes one console: its id, display name, the emulator package "
  "it launches, and the argument template with placeholders for the ROM path. A typical "
  "shape is\n\n"
  "```json\n{\n  \"id\": \"snes\",\n  \"name\": \"Super Nintendo\",\n  \"launch\": {\n    \"package\": \"com.retroarch\",\n    \"activity\": \"com.retroarch.browser.retroactivity.RetroActivityFuture\",\n    \"arguments\": \"-L cores/snes9x_libretro_android.so \\\"{file}\\\"\"\n  }\n}\n```\n\n"
  "The `{file}` token is replaced with the selected game's path at launch time.")

q("What is a theme.json file in a retro front-end?",
  "It is the data file that describes a custom look: colours, background images or "
  "videos, font choices, icon overlays and layout options for the home grid and detail "
  "pages. The front-end reads it to render the UI, so a theme is just structured data "
  "plus assets — you do not need to compile anything to ship a theme.")

q("How should I structure data-driven UI code so users can theme it?",
  "Keep presentation values out of the code. Load a schema-checked data object "
  "(for example `theme.json` or a platform record), map it to the UI layer, and give "
  "every field a sensible default so a missing value cannot crash the screen. Validate "
  "on load and fall back gracefully, then the same binary can look completely different "
  "depending on the data it is given.")

q("How do I launch another app from Android with arguments?",
  "Build an explicit or implicit `Intent` and pass the data as extras or as the data "
  "URI, then call `startActivity`. Many emulators accept an intent URI where the ROM "
  "path is encoded in the path and emulator flags are query parameters. Wrap the call "
  "in a `try/catch` for `ActivityNotFoundException` so a missing emulator shows a "
  "friendly message instead of crashing.")

# --------------------------------------------------------------------------- #
# Meta / self-reflection (helps her answer 'what have you learned?')
# --------------------------------------------------------------------------- #
q("What have you learned about coding?",
  "I have learned Kotlin and Jetpack Compose for Android, the Dart-free basics of "
  "building data-driven UIs, Python for scripting and tooling, and how emulator "
  "front-ends describe platforms and themes as JSON. More useful than any single "
  "language, I have learned the habits: write code that is easy to read, keep UI state "
  "in one place and flow it down, handle the null and the error case explicitly, test "
  "the logic on the JVM, and prefer small functions with clear names. Ask me for a "
  "topic and I will explain it or write the code.")

q("What is the most important thing to get right when learning to code?",
  "Learn to break a problem into small pieces and to read error messages carefully. "
  "Syntax you can look up; the things that compound are naming, keeping functions "
  "small, understanding where state lives, and testing as you go. Write code you can "
  "read again in six months.")

q("How do you approach a large codebase you have never seen?",
  "Start from the entry point and follow the data. Read the build file to see which "
  "libraries are in play, find the main screen or `main()` function, and trace one "
  "user action end to end — from the click, through the state holder, to the data "
  "layer. Once one path makes sense, the rest is variations on it. I resist rewriting "
  "until I understand why the current shape exists.")

q("Who are you?",
  "I am Anya, a small local coding assistant running entirely offline on this PC "
  "through Ollama. I know the formats used by retro emulator front-ends — platform "
  "JSON and theme.json — as well as Kotlin, Jetpack Compose and Python, and I am happy "
  "to just chat as well as write code.")

q("What can you help me with?",
  "Two things, mostly. We can chat — ask me anything, brainstorm, or explain something "
  "and I will answer in plain language. And I can write and review code: Python, Kotlin "
  "and Jetpack Compose for Android, plus emulator front-end config such as platforms "
  "and theme.json files. If you want raw code only, just say 'code only'.")

# --------------------------------------------------------------------------- #
# Kotlin — advanced language features
# --------------------------------------------------------------------------- #
q("What is an inline function and what is `reified` in Kotlin?",
  "An `inline` function has its body pasted into the call site by the compiler, which "
  "removes the lambda-object allocation and lets you use non-local returns. It is worth "
  "it for small higher-order helpers like `let`, `use` or your own `measure {}`. "
  "`reified` only works on an inline function: it keeps the type argument at runtime so "
  "you can write `is`, `T::class` or construct `T` — for example "
  "`inline fun <reified T> Gson.fromJson(json: String) = fromJson(json, T::class.java)`.")

q("What is a value class in Kotlin?",
  "A `@JvmInline value class` wraps a single property so the type is checked at compile "
  "time but erased to the underlying value at runtime — no heap allocation. Use it to "
  "make IDs, units or validated strings distinct: `@JvmInline value class UserId(val "
  "raw: String)` stops you passing a product id where a user id is expected.")

q("What is delegation with `by` in Kotlin?",
  "`by` forwards an implementation to another object. For properties it is used for lazy "
  "initialisation (`val x by lazy { ... }`) and observable properties; for classes it "
  "lets one class implement an interface by handing the calls to a field: `class "
  "Presenter(view: View) : View by view` gives you every `View` member for free and you "
  "only override what changes.")

q("What is a sealed interface and how is it different from a sealed class?",
  "Both restrict who can implement/extend them to the same module, so `when` can be "
  "exhaustive. A sealed *class* can hold state and a constructor; a sealed *interface* "
  "cannot hold state but a class can implement several of them. Use a sealed interface "
  "when you want the exhaustive-result pattern without inheriting a base class — common "
  "for `sealed interface UiState { object Loading : UiState; data class Ready(...) : "
  "UiState }`.")

q("How do Kotlin coroutines handle exceptions?",
  "An uncaught exception in a coroutine propagates to its parent Job and cancels the "
  "whole scope — that is structured concurrency doing its job. Wrap the risky part in "
  "`try/catch`, or use `coroutineScope { }` where a failure should cancel siblings, or "
  "`supervisorScope { }` where one child failing must not cancel the others. "
  "`CoroutineExceptionHandler` is the last resort for a root scope, not a replacement "
  "for catching where you can actually recover.")

q("What is a CoroutineScope and what is structured concurrency?",
  "A `CoroutineScope` is a lifetime: it owns a `Job` and a dispatcher, and every "
  "coroutine you launch in it is a child of that job. When the scope is cancelled its "
  "children are cancelled too, so nothing leaks. That parent/child relationship is "
  "structured concurrency. In Android, `viewModelScope` and `lifecycleScope` give you "
  "scopes tied to the screen's lifetime for free.")

q("What does `withContext` do?",
  "`withContext(dispatcher) { ... }` runs the block on another dispatcher and suspends "
  "until it returns, without blocking the calling thread. It is the idiomatic way to "
  "move work off the main thread: `withContext(Dispatchers.IO) { dao.load() }`. Unlike "
  "`launch`, it returns the block's value and keeps the same structured scope.")

q("What is the difference between Flow, StateFlow and SharedFlow?",
  "A `Flow` is a cold stream: it does nothing until collected, and each collector gets "
  "its own run — good for database or query results. `StateFlow` is a hot, always-has-a-"
  "value stream that conflates to the latest value — it is the modern replacement for "
  "LiveData as UI state. `SharedFlow` is hot and configurable: you choose replay and "
  "buffer, which suits one-off events such as navigation or a snackbar.")

q("How do I collect a Flow in Compose safely?",
  "Use `collectAsStateWithLifecycle()` so collection pauses when the screen is stopped "
  "and resumes when it is visible again — it respects the lifecycle and avoids wasted "
  "work in the background. `val uiState by viewModel.uiState.collectAsStateWithLifecycle()`. "
  "Plain `collectAsState()` keeps collecting even when the UI is not shown.")

q("What is `collectLatest` and when do I use it?",
  "`collectLatest` cancels the previous block whenever a new value arrives, so only the "
  "latest emission finishes. It is ideal for search-as-you-type or any change that "
  "should supersede the one before it. If you must finish every value, use `collect` "
  "instead.")

q("How do I debounce user input in Kotlin?",
  "Turn the input into a `Flow` and add operators:\n\n"
  "```kotlin\nqueryFlow\n    .debounce(300)\n    .distinctUntilChanged()\n    .flatMapLatest { repo.search(it) }\n    .collect { results -> show(results) }\n```\n\n"
  "`debounce` waits for a pause in typing, `distinctUntilChanged` drops repeats, and "
  "`flatMapLatest` cancels the previous search.")

q("What are the Kotlin features I notice most coming from Java?",
  "Null safety at the type level, data classes, extension functions, `when` expressions "
  "that return a value, default and named arguments, lambdas with a trailing-block "
  "syntax, and coroutines instead of callbacks. It is Java interoperability that makes "
  "this practical — you can adopt these one file at a time.")

q("What is the difference between Sequence and List in Kotlin?",
  "`List` operations are eager: each `map`/`filter` builds a whole new list. A `Sequence` "
  "is lazy: the operators run one element at a time only when a terminal operation "
  "(`toList`, `first`, `sum`) asks. For short collections a list is fine and faster; for "
  "long chains or large or infinite inputs, a sequence avoids intermediate allocations.")

q("How do I write an extension function for a generic type?",
  "Declare the type parameter on the function, not the receiver: "
  "`fun <T> List<T>.secondOrNull(): T? = getOrNull(1)`. The receiver can be any type, "
  "including nullable ones (`fun String?.orDash() = this ?: \"-\"`), which is how the "
  "standard library adds helpers to existing classes without touching them.")

q("What is the difference between `apply`, `also`, `let`, `run` and `with`?",
  "`apply` and `also` return the *receiver* (configure then keep using it); `let`, `run` "
  "and `with` return the *lambda result*. `apply` and `run`/`with` use `this`; `let` and "
  "`also` use `it`. A rule of thumb: `apply` to configure an object, `let` to "
  "transform or null-check, `also` for a side effect like logging, `run`/`with` to "
  "compute a value from an object.")

# --------------------------------------------------------------------------- #
# Jetpack Compose — performance and patterns
# --------------------------------------------------------------------------- #
q("How do I avoid unnecessary recomposition in Compose?",
  "Keep the state read as low in the tree as possible, pass stable types (data classes "
  "with `val`s, `ImmutableList`) instead of mutable collections, wrap lambdas with "
  "`remember` so their identity is stable, and prefer `derivedStateOf` to reading many "
  "states in one composable. Compose already skips a composable whose inputs did not "
  "change, so the goal is to help it decide that.")

q("What does `key` do in a LazyColumn?",
  "`items(list, key = { it.id })` gives each row a stable identity. Compose can then "
  "keep a row's state with the row when the list is reordered or an item is removed, "
  "instead of matching state to a position. Without a key you can see scroll position or "
  "animations jump when the data changes.")

q("What makes a class `@Stable` or `@Immutable` in Compose?",
  "Compose treats a type as stable if it cannot change after construction and its "
  "`equals` reflects that — primitive and `String` types are stable, a `data class` of "
  "stable types is inferred stable. Marking a class `@Immutable` (or `@Stable` for a "
  "type with observable but consistent state) is a promise that lets the compiler skip "
  "recomposition of composables that only take it as a parameter.")

q("What is the order of modifiers and why does it matter?",
  "Modifiers apply left to right and each one wraps the result of the previous, so "
  "`Modifier.padding(8.dp).background(Red)` puts padding *outside* the coloured "
  "background, while `Modifier.background(Red).padding(8.dp)` colours the pad too. Read "
  "them like layers painted in order: size and padding first, then background/border, "
  "then click/scroll behaviour.")

q("What is the difference between LaunchedEffect, DisposableEffect and SideEffect?",
  "`LaunchedEffect(key)` runs a suspending block when it enters composition and cancels "
  "and restarts it when `key` changes — the normal place for loading data or animating. "
  "`DisposableEffect(key)` gives you a `onDispose` block for a resource to release. "
  "`SideEffect` runs after every successful recomposition with no coroutine and no key, "
  "for pushing state out to a non-Compose API.")

q("How do I animate a value in Compose?",
  "For a simple value use `animateFloatAsState(target)` and read `.value`. For more "
  "control use `Animatable` and drive it with `animateTo` from a coroutine. Visibility, "
  "enter and exit have ready-made helpers in `AnimatedVisibility`. All animations check "
  "`LocalMotionDurationScale`, so they respect the system's reduced-motion setting.")

q("How does navigation work with navigation-compose?",
  "Add a `NavHost` with a start destination and a set of `composable(\"route\")` blocks, "
  "then navigate with `navController.navigate(\"detail/42\")` and read arguments from "
  "`backStackEntry.arguments`. Destinations are just composables, so each screen keeps "
  "its own ViewModel scoped to its back-stack entry — which is why navigation is the "
  "cleanest way to give each screen independent state.")

q("What is Material 3 theming in Compose?",
  "Wrap the app in `MaterialTheme` with a `ColorScheme`, `Typography` and `Shapes`. The "
  "colour scheme is built from a small set of seed roles (`primary`, `surface`, "
  "`onSurface`, ...) that you can generate with dynamic colour on Android 12+ or supply "
  "yourself for brand themes. Reading `MaterialTheme.colorScheme` in a composable is how "
  "the palette stays consistent and dark-mode aware.")

q("How do I show a dialog or bottom sheet in Compose?",
  "Dialogs are small overlay composables — `AlertDialog` for a confirm/cancel, "
  "`Dialog` for a custom layout — shown conditionally from state (`if (show) { "
  "AlertDialog(...) }`). A bottom sheet uses `ModalBottomSheet` and is also shown from "
  "state; drive both from a boolean or a nullable model so dismissing is just setting "
  "the state back.")

q("How do I handle a text field in Compose?",
  "Use `value` + `onValueChange` on `OutlinedTextField` with the value held in a "
  "`rememberSaveable` or hoisted into the ViewModel:\n\n"
  "```kotlin\nvar text by rememberSaveable { mutableStateOf(\"\") }\nOutlinedTextField(\n    value = text,\n    onValueChange = { text = it },\n    label = { Text(\"Search\") }\n)\n```\n\n"
  "The field is stateless; you own the string. In a ViewModel the text survives rotation "
  "and process death.")

q("How do I make a responsive layout in Compose?",
  "Read the available width with `BoxWithConstraints` or `WindowSizeClass`, then choose "
  "the layout: a single column on a phone, a list-detail split on a tablet or foldable. "
  "Handle the size classes rather than device models so the same screen adapts to "
  "resizing and multi-window.")

q("What is the difference between a @Composable function and a normal function?",
  "A `@Composable` function describes UI; it is called by the Compose runtime, can be "
  "skipped or re-run, and must follow the rules of composition (call composables only in "
  "the right places). A normal function is plain Kotlin you can call from a test. The "
  "practical rule is to keep logic in normal functions and turn them into UI state in a "
  "composable, so the logic stays easy to test.")

q("How do I preview different states of a screen in Compose?",
  "Write small `@Preview` wrappers around the stateless version of the screen and pass "
  "fixed data:\n\n"
  "```kotlin\n@Preview(showBackground = true)\n@Composable\nfun ScreenLoading() = AppTheme { HomeScreen(UiState.Loading) }\n```\n\n"
  "Because the screen takes its state as a parameter you can preview loading, empty, "
  "error and success side by side without running the app.")

q("How do I do pull-to-refresh in Compose?",
  "Use `PullToRefreshBox` (Material 3) with an `isRefreshing` flag from your state and "
  "an `onRefresh` callback that triggers the reload:\n\n"
  "```kotlin\nPullToRefreshBox(isRefreshing = state.isRefreshing, onRefresh = vm::refresh) {\n    LazyColumn { /* rows */ }\n}\n```\n\n"
  "The indicator is the framework's; you only own the boolean and the reload.")

# --------------------------------------------------------------------------- #
# Android architecture, data and background work
# --------------------------------------------------------------------------- #
q("What is clean architecture on Android in practical terms?",
  "Three layers with dependencies pointing inward: a data layer (retrofit/room/datastore "
  "behind repositories), a domain layer (models and, optionally, use cases with pure "
  "Kotlin), and a UI layer (Compose screens + ViewModels). The UI depends on the domain, "
  "the domain knows nothing about Android, and the data layer implements the interfaces "
  "the domain declares. The payoff is that you can swap the network or database and test "
  "the rules without a device.")

q("What are use cases and do I need them?",
  "A use case is a small class with one public `operator fun invoke(...)` that expresses "
  "one thing the app can do (`GetUserProfile`, `ToggleFavorite`). They are optional: with "
  "a thin app the ViewModel can call the repository directly. Add them when several "
  "ViewModels share the same logic, or when a rule is worth naming and testing on its "
  "own.")

q("How do I model UI state with a sealed interface?",
  "Give the screen one state object that a `when` must handle:\n\n"
  "```kotlin\nsealed interface UiState {\n    data object Loading : UiState\n    data class Ready(val items: List<Item>) : UiState\n    data class Error(val message: String) : UiState\n}\n```\n\n"
  "The composable then renders each branch, and adding a state makes the compiler point "
  "at every place that must change.")

q("How do I map DTOs to domain models to UI models?",
  "Keep the layers separate with small mapper functions: the network DTO mirrors the "
  "JSON (`@Serializable`), the domain model is the shape the app actually wants, and the "
  "UI model carries only what the screen draws. Mapping in one direction keeps a server "
  "change from leaking into the UI, and the mappers are trivial to unit test.")

q("What is the difference between a Result type and throwing exceptions?",
  "A `Result` (or your own `sealed interface Outcome`) makes failure part of the return "
  "type, so the caller must handle it and the function stays easy to test. Exceptions "
  "are better for truly exceptional, unrecoverable cases. In an Android repository, "
  "catch the network exception at the boundary and return a typed failure so the "
  "ViewModel can show a message instead of crashing.")

q("How do I structure a Hilt module?",
  "A module is an `@Module` annotated object with `@Provides` functions (or "
  "`@Binds` for an interface to its implementation), installed in a `@InstallIn` "
  "component. Create a different module per area — network, database, repository — and "
  "scope expensive singletons with `@Singleton`. Keep constructor injection as the "
  "default and use `@Provides` only for types you do not own, like `OkHttpClient`.")

q("What is DataStore and how is it better than SharedPreferences?",
  "DataStore stores key/value data with a coroutine and Flow API, so reads and writes "
  "are asynchronous and observable instead of blocking. It exposes changes as a `Flow` "
  "you can collect, and it will not throw the way SharedPreferences can when the main "
  "thread blocks on disk. For structured data use Proto DataStore.")

q("How do I use SavedStateHandle in a ViewModel?",
  "Inject `SavedStateHandle` into the ViewModel to read navigation arguments and keep "
  "values across process death — `savedStateHandle.getStateFlow(\"query\", \"\")`. "
  "Unlike a plain field, anything you put there is restored if Android kills and "
  "recreates the process, which rotation alone does not guarantee.")

q("How does Paging 3 work with Room and Retrofit?",
  "Room and Retrofit both expose a `PagingSource` (or you map a response into one); the "
  "repository turns it into a `Flow<PagingData<T>>`, the ViewModel exposes that, and the "
  "UI collects it with `collectAsLazyPagingItems()` and renders with `LazyColumn`. Paging "
  "loads pages on demand and retries failed loads, so you never hold the whole list in "
  "memory.")

q("What are WorkManager constraints and how do I chain work?",
  "A `Constraints` object says when a worker may run (network connected, charging, "
  "battery not low). WorkManager runs it when the conditions hold and survives reboot. "
  "Chain with `beginWith(a).then(b)` for ordered work or `WorkManager.beginUniqueWork` to "
  "deduplicate. Use it for deferred, guaranteed work — not for work the user is waiting "
  "on, which belongs in a coroutine.")

q("How do I observe Room data as a Flow in a ViewModel?",
  "Return `Flow<List<Entity>>` from the DAO query, map it to domain models in the "
  "repository with `.map { }`, and expose it as a `StateFlow` from the ViewModel:\n\n"
  "```kotlin\nval notes = dao.observeAll()\n    .map { rows -> rows.map(Note::toDomain) }\n    .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())\n```\n\n"
  "Room re-emits the query whenever the table changes, so the UI updates by itself.")

q("What is the difference between process death and a configuration change?",
  "A configuration change (rotation, locale, dark mode) destroys and recreates the "
  "activity but keeps the process, so ViewModels and `rememberSaveable` survive. Process "
  "death is the system killing the whole app to reclaim memory: only `SavedStateHandle` "
  "and `rememberSaveable` values come back. Anything else is lost, which is why "
  "important input goes in saved state.")

# --------------------------------------------------------------------------- #
# Testing
# --------------------------------------------------------------------------- #
q("How do I test a suspend function with runTest?",
  "Use `kotlinx-coroutines-test`: `runTest { ... }` gives a virtual clock so `delay` and "
  "timeouts skip instantly. Put the code under test in the test body and assert on the "
  "result:\n\n"
  "```kotlin\n@Test\nfun reloadsItems() = runTest {\n    val vm = makeViewModel()\n    vm.reload()\n    assertEquals(3, vm.uiState.value.items.size)\n}\n```\n\n"
  "For a replaceable dispatcher, inject `StandardTestDispatcher` into the ViewModel so "
  "it shares the test clock.")

q("How do I mock with MockK?",
  "`mockk<T>()` makes a mock, `every { x.load() } returns data` stubs a call, and "
  "`verify { x.load() }` checks it happened. Use `coEvery`/`coVerify` for suspend "
  "functions, `relaxed = true` for a throwaway collaborator, and `slot` to capture an "
  "argument you want to assert on. Prefer mocking interfaces you own over concrete "
  "framework classes.")

q("How do I test a Flow with Turbine?",
  "Turbine collects a flow in a test coroutine and lets you assert emissions in order:\n\n"
  "```kotlin\nflow.test {\n    assertEquals(Loading, awaitItem())\n    assertEquals(Ready(items), awaitItem())\n    awaitComplete()\n}\n```\n\n"
  "`awaitItem` suspends until the next value, so there is no polling or arbitrary "
  "delay.")

q("How do I test a Compose screen?",
  "Use `createComposeRule()`, set the content with fixed state, then query with "
  "`onNodeWithText(...)` and act with `performClick()`:\n\n"
  "```kotlin\nrule.setContent { HomeScreen(UiState.Ready(listOf(item))) }\nrule.onNodeWithText(\"Buy\").performClick()\nrule.onNodeWithText(\"Added\").assertIsDisplayed()\n```\n\n"
  "These are instrumented tests but they need no backend — you drive the stateless "
  "screen directly.")

# --------------------------------------------------------------------------- #
# Gradle, build and tooling
# --------------------------------------------------------------------------- #
q("What are Gradle version catalogs?",
  "A `gradle/libs.versions.toml` file declares versions, libraries and plugins once, and "
  "modules reference them as `libs.androidx.core.ktx`. Gradle surfaces updates and "
  "renames in the IDE, and there is a single place to bump a version instead of hunting "
  "through every `build.gradle.kts`.")

q("What is a Gradle task and how do I define my own?",
  "A task is a named unit of work in the build graph (`assembleDebug`, `test`, `lint`). "
  "You can register your own in a `build.gradle.kts` and wire it to depend on others. "
  "Most projects do not need custom tasks — the plugin-provided ones cover builds, "
  "tests, lint and publish — but a task is the right place for a repeatable project-"
  "specific step.")

q("What does the 'Duplicate class' build error mean?",
  "Two dependencies bring the same class onto the classpath — a common cause is "
  "mixing a library with a bundled copy of one of its transitive dependencies, or two "
  "versions of the same artifact. Run the dependency tree, exclude the offending "
  "transitive dependency, or align versions. It is a classpath conflict, not a code bug.")

q("What are R8 keep rules and when do I need them?",
  "R8 shrinks, optimises and obfuscates release builds. It removes code it thinks is "
  "unused, which can break reflection, serialization and Gson/Moshi models. A `-keep` "
  "rule tells it to leave those classes alone. If a release build crashes where debug "
  "works, missing keep rules are the first thing to suspect.")

# --------------------------------------------------------------------------- #
# Python
# --------------------------------------------------------------------------- #
q("What is a comprehension in Python and when should I use one?",
  "A comprehension builds a collection in one expression: `squares = [n * n for n in "
  "range(10) if n % 2 == 0]` is a filter and a map together. It is clearer and faster "
  "than an append loop, and there are dict and set forms. Keep it to one `for` and at "
  "most one condition; if it needs more, write a normal loop so a reader can follow it.")

q("What is the difference between a list, tuple and set in Python?",
  "A `list` is an ordered, mutable sequence; a `tuple` is ordered and immutable (use it "
  "for fixed records and as a dict key); a `set` is unordered, mutable and stores unique "
  "values with fast membership tests. Choose by intent: order and change -> list, a "
  "fixed record -> tuple, uniqueness or 'is it in here?' -> set.")

q("How do I read and write JSON in Python?",
  "Use the `json` module:\n\n"
  "```python\nimport json\n\nwith open(\"config.json\", encoding=\"utf-8\") as fh:\n    data = json.load(fh)\n\ndata[\"count\"] += 1\n\nwith open(\"config.json\", \"w\", encoding=\"utf-8\") as fh:\n    json.dump(data, fh, indent=2, ensure_ascii=False)\n```\n\n"
  "Always pass `encoding=\"utf-8\"`, and use `ensure_ascii=False` so non-English text "
  "stays readable.")

q("How do I handle exceptions in Python properly?",
  "Catch the narrowest exception you can actually handle, and let the rest propagate: "
  "`try: value = int(text) except ValueError: value = 0`. Avoid a bare `except:` — it "
  "hides bugs and even catches Ctrl+C. Use `finally` for cleanup or, better, a `with` "
  "block. Raise a specific exception with a useful message when your own code detects a "
  "bad state.")

q("What is a virtual environment and why use one?",
  "A virtual environment is a private folder of installed packages for one project. It "
  "stops two projects that need different versions of a library from fighting over the "
  "same global install:\n\n"
  "```powershell\npython -m venv .venv\n.\\.venv\\Scripts\\activate\npip install requests\n```\n\n"
  "Record what you installed with `pip freeze > requirements.txt` so the setup is "
  "repeatable.")

q("How do I add type hints to a Python function?",
  "Annotate parameters and the return type; the annotations are documentation and are "
  "checked by tools like mypy or pyright, not enforced at runtime:\n\n"
  "```python\ndef average(values: list[float]) -> float:\n    return sum(values) / len(values)\n```\n\n"
  "Use `X | None` for optional values and `collections.abc` types for interfaces. Hints "
  "make large codebases far easier to navigate.")

q("What is a dataclass in Python?",
  "`@dataclass` generates `__init__`, `__repr__` and `__eq__` from the annotated fields "
  "so you stop hand-writing boilerplate:\n\n"
  "```python\nfrom dataclasses import dataclass\n\n@dataclass\nclass Point:\n    x: float\n    y: float\n    label: str = \"\"\n```\n\n"
  "Add `frozen=True` for an immutable, hashable version. It is the Pythonic way to hold "
  "structured data.")

q("How do I use asyncio in Python?",
  "Mark the work as `async def` functions, `await` the I/O inside them, and run the "
  "entry point with `asyncio.run(main())`. Gather independent tasks with "
  "`await asyncio.gather(a(), b())` so they overlap instead of running one after the "
  "other. Async helps when you are waiting on I/O; CPU-bound work belongs in a process "
  "pool, not the event loop.")

q("How do I call a REST API in Python?",
  "Use `requests` for a simple synchronous call:\n\n"
  "```python\nimport requests\n\nr = requests.get(\"https://api.example.com/items\",\n                 params={\"limit\": 10}, timeout=10)\nr.raise_for_status()\nfor item in r.json()[\"items\"]:\n    print(item[\"name\"])\n```\n\n"
  "Always set a `timeout` and call `raise_for_status()` so an HTTP error becomes an "
  "exception instead of silently bad data.")

# --------------------------------------------------------------------------- #
# Git and engineering habits
# --------------------------------------------------------------------------- #
q("What is the difference between git merge and git rebase?",
  "`merge` joins two branches and creates a merge commit, preserving the real history "
  "and branch shape. `rebase` replays your commits on top of another branch, producing a "
  "linear history but rewriting commit hashes. Rebase a private feature branch before "
  "sharing it for a tidy history; never rebase a branch others have already pulled — "
  "the rewritten commits will fight their copies.")

q("What is git stash for?",
  "`git stash` shelves your uncommitted changes so you can switch branches or pull "
  "cleanly, then `git stash pop` brings them back. It is a short-term parking spot, not "
  "a backup — commit work you care about, and use branches for anything longer than a "
  "quick context switch.")

q("What is the difference between git reset and git revert?",
  "`reset` moves your branch pointer and can discard commits — safe on local work you "
  "have not pushed, dangerous on shared history. `revert` adds a new commit that undoes "
  "an earlier one, so history is preserved and it is safe on anything already pushed. "
  "Rule of thumb: reset locally, revert in public.")

q("How do I write a good commit message?",
  "One short imperative subject line (\"Fix crash when the list is empty\"), a blank "
  "line, then a body that explains *why* if the change is not obvious. Keep each commit "
  "focused on one change so it can be reviewed and reverted on its own. Future you, "
  "reading `git log` to find when a bug appeared, will thank you.")

q("What is Big-O notation in practice?",
  "It describes how work grows as the input grows. A single loop over n items is O(n); a "
  "nested loop over the same list is O(n²); looking something up in a hash map is "
  "roughly O(1). In practice: a list membership test inside a loop is the classic "
  "accidental O(n²) — replace it with a set. Prefer the simplest structure that keeps "
  "the hot path out of that trap.")

q("How do I debug a crash I cannot reproduce?",
  "Get the full stack trace and the exact steps and inputs from the report. Read the "
  "trace from the top frame in your own code down, not the framework frames at the "
  "bottom. Add logging around the suspected state, then write a failing test that "
  "encodes the reproduction — once it is a test, the fix stays fixed.")

q("How do I review someone else's code?",
  "Read it for intent first: does it do what the description says, and is the design "
  "sound? Then check the details — edge cases, error handling, naming, tests. Ask "
  "questions instead of issuing orders, praise what is good, and separate must-fix "
  "correctness issues from optional style nits so the author knows what actually "
  "matters.")

q("What makes a function good?",
  "It does one thing, its name says what that is, it takes the data it needs as "
  "parameters instead of reaching for globals, and it is short enough to hold in your "
  "head. It handles the failure case rather than assuming success, and it has no hidden "
  "effects a caller would not expect. If you cannot name it without 'and', it is two "
  "functions.")

# --------------------------------------------------------------------------- #
# Emulator front-end / theming — deeper answers
# --------------------------------------------------------------------------- #
q("How should a front-end scrape and cache game metadata?",
  "Fetch metadata from a public source (for example ScreenScraper) in the background, "
  "store it in a local database keyed by the ROM's hash or path, and never block the UI "
  "on the network. Queue missing entries, retry failures with a delay, and let the grid "
  "show a placeholder until the artwork arrives. Caching means the second launch is "
  "instant and works offline.")

q("How do I validate a theme.json against a schema?",
  "Define a schema (JSON Schema, or a Kotlin `@Serializable` model with defaults), parse "
  "the file into it, and treat a parse failure as 'use the default theme' rather than a "
  "crash. Give every field a default so a partial theme still renders, and report the "
  "problem to the user with the line or field that was wrong. Never trust a user file to "
  "be complete.")

q("How do I keep a front-end fast with thousands of games?",
  "Load the list in pages from a database, render it with a keyed lazy grid, and load "
  "artwork lazily with a memory-and-disk image cache. Keep the query off the main "
  "thread, avoid rebuilding the whole list when one field changes, and precompute "
  "sort/search keys. The bottleneck is almost always images and main-thread work, not "
  "the number of rows.")

q("How do I support custom fonts and icons in a theme?",
  "Reference the font and icon files by path in the theme data, load them once and cache "
  "them, and fall back to the built-in typeface if a file is missing or unreadable. Pass "
  "the resolved assets down through a `CompositionLocal` so any composable can read the "
  "current theme without threading parameters through the whole tree.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=r"dataset\course.jsonl")
    args = ap.parse_args()

    rows, seen = [], set()
    for question, answer in C:
        key = question.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        rows.append({"instruction": question, "input": "", "output": answer})

    random.shuffle(rows)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[+] {len(rows)} course Q&A examples -> {args.out}")


if __name__ == "__main__":
    main()
