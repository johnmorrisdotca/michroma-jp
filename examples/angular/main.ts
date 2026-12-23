import "@angular/compiler";
import { Component } from "@angular/core";
import { bootstrapApplication } from "@angular/platform-browser";

@Component({
  selector: "app-title",
  template: `<h1>HORIZON</h1><p>ホライズン</p>`,
  styles: `
    h1, p { font-family: "Microma JP", sans-serif; font-synthesis: none; }
    h1 { font-weight: 700; }
  `,
})
class TitleComponent {}

bootstrapApplication(TitleComponent);
