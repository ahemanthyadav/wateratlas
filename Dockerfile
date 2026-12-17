FROM nginx:alpine

# Copy pre-built static site (SvelteKit adapter-static output)
COPY site/build/ /usr/share/nginx/html/

# Copy versioned data files (/v1/ API)
COPY site/static/v1/ /usr/share/nginx/html/v1/

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
