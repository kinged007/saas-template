{{- define "sproutkit.fullname" -}}
{{- printf "%s-%s" .Release.Name "sproutkit" | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "sproutkit.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" -}}
{{- end -}}
